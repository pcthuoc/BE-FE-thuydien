import csv
import io
import os
from decimal import Decimal, InvalidOperation

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import ListView

from ..models import Profile, InterpolationTable
from ..models.interpolation import TABLE_TYPE_CHOICES, InterpolationRow
from station.services.calculation_engine import invalidate_table_cache
from station.tasks import run_calculation_engine as _run_engine_task


def _parse_csv_rows(csv_file) -> list:
    """
    Parse CSV file upload thành list dict rows.
    Hỗ trợ 2 cột (x, z) và 3 cột (x, y, z).
    Trả về list of (x, y_or_None, z) Decimal tuples.
    """
    text = csv_file.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    cols = [c.strip().lower() for c in (reader.fieldnames or [])]

    if len(cols) < 2:
        raise ValueError("CSV phải có ít nhất 2 cột.")

    x_col = cols[0]
    is_3col = len(cols) >= 3
    y_col = cols[1] if is_3col else None
    z_col = cols[2] if is_3col else cols[1]

    rows = []
    for i, row in enumerate(reader, start=2):
        try:
            x = Decimal(str(row[x_col]).strip())
            y = Decimal(str(row[y_col]).strip()) if y_col else None
            z = Decimal(str(row[z_col]).strip())
            rows.append((x, y, z))
        except (InvalidOperation, KeyError, TypeError) as e:
            raise ValueError(f"Lỗi dòng {i}: {e}")

    return rows


def _can_write_interpolation(user):
    if user.is_superuser:
        return True
    profile = getattr(user, "profile", None)
    if not profile:
        return False
    return profile.has_role(Profile.ROLE_ENGINEER)


class InterpolationTableListView(LoginRequiredMixin, ListView):
    model = InterpolationTable
    template_name = "interpolation/list.html"
    context_object_name = "tables"
    login_url = reverse_lazy("login")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["segment"] = "interpolation-tables"
        context["table_type_choices"] = TABLE_TYPE_CHOICES
        return context


class InterpolationTableUploadView(LoginRequiredMixin, View):
    login_url = reverse_lazy("login")
    success_url = reverse_lazy("interpolation-tables")

    def post(self, request):
        if not _can_write_interpolation(request.user):
            messages.error(request, "Bạn không đủ quyền để thêm bảng nội suy.")
            return redirect(self.success_url)

        table_type = request.POST.get("table_type", "").strip()
        version = request.POST.get("version", "").strip()
        name = request.POST.get("name", "").strip()
        valid_from = request.POST.get("valid_from", "").strip()
        valid_to = request.POST.get("valid_to", "").strip()
        csv_file = request.FILES.get("file")

        if not table_type or not version or not valid_from or not valid_to:
            messages.error(request, "Vui lòng điền đầy đủ các trường bắt buộc.")
            return redirect(self.success_url)

        if not csv_file:
            messages.error(request, "Vui lòng chọn file CSV.")
            return redirect(self.success_url)

        if InterpolationTable.objects.filter(table_type=table_type, version=version).exists():
            messages.error(request, f"Bảng {table_type} - {version} đã tồn tại.")
            return redirect(self.success_url)

        # Parse CSV trước khi tạo record (để báo lỗi sớm nếu file lỗi)
        try:
            parsed_rows = _parse_csv_rows(csv_file)
        except ValueError as e:
            messages.error(request, f"File CSV không hợp lệ: {e}")
            return redirect(self.success_url)

        if not parsed_rows:
            messages.error(request, "File CSV không có dữ liệu.")
            return redirect(self.success_url)

        # Reset con trỏ file để Django lưu lại đúng nội dung
        csv_file.seek(0)

        table = InterpolationTable.objects.create(
            table_type=table_type,
            version=version,
            name=name,
            source_file=csv_file,
            valid_from=valid_from,
            valid_to=valid_to,
            uploaded_at=timezone.now(),
        )

        # Import rows vào DB
        InterpolationRow.objects.bulk_create([
            InterpolationRow(table=table, x_value=x, y_value=y, z_value=z)
            for x, y, z in parsed_rows
        ])

        # Invalidate Redis cache nếu có
        invalidate_table_cache(table.id)
        _run_engine_task.delay()

        messages.success(
            request,
            f"Đã thêm bảng {table_type} - {version} ({csv_file.name}) với {len(parsed_rows)} dòng dữ liệu."
        )
        return redirect(self.success_url)

    def get(self, request):
        return redirect(self.success_url)


class InterpolationTableDownloadView(LoginRequiredMixin, View):
    login_url = reverse_lazy("login")

    def get(self, request, table_id):
        table = get_object_or_404(InterpolationTable, pk=table_id)

        if not table.source_file:
            raise Http404("Bảng này chưa có file.")

        file_path = table.source_file.path
        if not os.path.isfile(file_path):
            raise Http404("File không tồn tại trên server.")

        filename = f"{table.table_type}_{table.version}.csv"
        return FileResponse(
            open(file_path, "rb"),
            as_attachment=True,
            filename=filename,
        )


class InterpolationTableReimportView(LoginRequiredMixin, View):
    """Nạp lại dữ liệu InterpolationRow từ source_file đang lưu trên disk."""
    login_url = reverse_lazy("login")
    success_url = reverse_lazy("interpolation-tables")

    def post(self, request, table_id):
        if not _can_write_interpolation(request.user):
            messages.error(request, "Bạn không đủ quyền.")
            return redirect(self.success_url)

        table = get_object_or_404(InterpolationTable, pk=table_id)

        if not table.source_file:
            messages.error(request, f"Bảng {table.table_type} - {table.version} chưa có file CSV.")
            return redirect(self.success_url)

        try:
            with table.source_file.open("rb") as f:
                parsed_rows = _parse_csv_rows(f)
        except (ValueError, OSError) as e:
            messages.error(request, f"Lỗi đọc file CSV: {e}")
            return redirect(self.success_url)

        if not parsed_rows:
            messages.error(request, "File CSV không có dữ liệu.")
            return redirect(self.success_url)

        InterpolationRow.objects.filter(table=table).delete()
        InterpolationRow.objects.bulk_create([
            InterpolationRow(table=table, x_value=x, y_value=y, z_value=z)
            for x, y, z in parsed_rows
        ])
        invalidate_table_cache(table.id)
        _run_engine_task.delay()

        messages.success(
            request,
            f"Đã nạp lại {len(parsed_rows)} dòng cho bảng {table.table_type} - {table.version}."
        )
        return redirect(self.success_url)

    def get(self, request, table_id):
        return redirect(self.success_url)


class InterpolationTableDeleteView(LoginRequiredMixin, View):
    login_url = reverse_lazy("login")
    success_url = reverse_lazy("interpolation-tables")

    def post(self, request, table_id):
        if not _can_write_interpolation(request.user):
            messages.error(request, "Bạn không đủ quyền để xóa bảng nội suy.")
            return redirect(self.success_url)

        table = get_object_or_404(InterpolationTable, pk=table_id)
        label = f"{table.table_type} - {table.version}"
        # Xóa file trên disk
        if table.source_file:
            try:
                os.remove(table.source_file.path)
            except OSError:
                pass
        table.delete()
        messages.success(request, f"Đã xóa bảng {label}.")
        return redirect(self.success_url)

    def get(self, request, table_id):
        return redirect(self.success_url)
