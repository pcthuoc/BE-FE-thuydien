# Security Porting README (Django)

Tai lieu nay tong hop bo quy chuan bao mat toi thieu de port sang project moi, dua tren luong code hien tai cua project.

## 1) Muc tieu

- Chan truy cap trai phep (authn + authz).
- Tranh IDOR (Insecure Direct Object Reference), tranh user A sua du lieu user B.
- Giam loi CSRF, brute force, spam endpoint, mass assignment.
- Chuan hoa response va logging de de audit.

## 2) Nguyen tac bat buoc

1. Tat ca endpoint co tac dong thay doi du lieu phai:
- Yeu cau dang nhap (`login_required` hoac `LoginRequiredMixin`).
- Gioi han method (`@require_POST`, `@require_http_methods`).
- Kiem tra quyen theo user hien tai (object-level permission).
- Co CSRF hop le.

2. Khong tin du lieu tu client:
- Khong tin `user_id`/`owner_id` gui len tu form/JSON.
- Luon suy ra owner tu `request.user` hoac query object theo user hien tai.

3. Phan tach endpoint:
- Page/form endpoint (GET/POST) de cap nhat thong tin lon.
- Action endpoint nho (JSON) cho cac tac vu nhu generate token.

4. Tra ve ma loi dung:
- `403` khi khong du quyen.
- `404` khi object khong ton tai hoac khong thuoc user hien tai.
- `429` khi vuot tan suat.
- `400` khi input sai.

## 3) Kiem tra quyen theo user hien tai (quan trong nhat)

## 3.1 Quy tac cot loi

- Neu endpoint thao tac tren du lieu user-ca-nhan, object phai duoc bind voi `request.user`.
- Khong lay object bang `id` roi moi kiem tra sau. Tot nhat query co dieu kien owner ngay tu dau.

Vi du tot:

```python
profile = get_object_or_404(Profile, user=request.user)
```

Vi du nguy hiem:

```python
profile = get_object_or_404(Profile, id=request.POST["profile_id"])
# Neu thieu check owner o day -> IDOR
```

## 3.2 Mau cho Function-Based View (FBV)

```python
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.core.exceptions import PermissionDenied

@login_required
@require_POST
def update_my_setting(request):
    profile = request.user.profile  # always bind to current user

    # Optional explicit check for special policies
    if profile.mute:
        raise PermissionDenied("Account is not allowed to perform this action")

    # Parse and validate input safely
    value = request.POST.get("timezone")
    if not value:
        return JsonResponse({"error": "timezone is required"}, status=400)

    profile.timezone = value
    profile.save(update_fields=["timezone"])

    return JsonResponse({"ok": True})
```

## 3.3 Mau cho Class-Based View (CBV)

```python
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.views.generic import UpdateView

class MyProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = Profile
    fields = ["timezone", "language"]
    template_name = "user/edit-profile.html"

    def get_object(self, queryset=None):
        # Hard-bind object to current user
        return self.request.user.profile

    def dispatch(self, request, *args, **kwargs):
        if request.user.profile.mute:
            raise PermissionDenied()
        return super().dispatch(request, *args, **kwargs)
```

## 3.4 Object-level permission cho object bat ky

Truong hop URL co `pk`:

```python
obj = get_object_or_404(Document, pk=pk, owner=request.user)
```

Neu can chia role:

```python
if not (request.user.is_staff or obj.owner_id == request.user.id):
    raise PermissionDenied()
```

## 3.5 Pattern khuyen nghi

- Luon uu tien query kem owner: `Model.objects.filter(owner=request.user, ...)`.
- Neu object la profile nguoi dung dang nhap, uu tien `request.user.profile`.
- Neu endpoint admin, check ro `request.user.is_superuser`/permission codename.

## 3.6 Trien khai thuc te theo tung kieu endpoint

### A. Endpoint cap nhat chinh chu (my profile, my settings)

Khong can nhan `user_id` tu client. Luon bind truc tiep theo user dang login.

```python
@login_required
@require_POST
def update_my_profile(request):
  profile = request.user.profile

  form = ProfileForm(request.POST, instance=profile, user=request.user)
  if not form.is_valid():
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)

  form.save()
  return JsonResponse({"ok": True})
```

Khi da la "my profile", khong de client truyen `profile_id`.

### B. Endpoint co `pk` tren URL (document, post, order)

Dung 1 query vua tim object vua check owner:

```python
@login_required
@require_POST
def update_document(request, pk):
  doc = get_object_or_404(Document, pk=pk, owner=request.user)
  # doc da an toan, user khac se bi 404
  ...
```

Neu quy tac la admin hoac owner moi duoc sua:

```python
doc = get_object_or_404(Document, pk=pk)
if not (request.user.is_staff or doc.owner_id == request.user.id):
  raise PermissionDenied()
```

### C. Class-Based View voi object-level permission

```python
class DocumentUpdateView(LoginRequiredMixin, UpdateView):
  model = Document
  form_class = DocumentForm

  def get_queryset(self):
    # Cach an toan nhat: filter owner ngay trong queryset
    qs = super().get_queryset()
    if self.request.user.is_staff:
      return qs
    return qs.filter(owner=self.request.user)
```

Uu diem: Neu object khong thuoc user hien tai thi tu dong 404, khong can viet check lap lai.

### D. DRF (neu project moi dung API Framework)

Tach ro phan xac thuc va phan quyen object-level.

```python
from rest_framework.permissions import BasePermission

class IsOwnerOrStaff(BasePermission):
  def has_object_permission(self, request, view, obj):
    return request.user and request.user.is_authenticated and (
      request.user.is_staff or obj.owner_id == request.user.id
    )
```

```python
class DocumentViewSet(ModelViewSet):
  serializer_class = DocumentSerializer
  permission_classes = [IsAuthenticated, IsOwnerOrStaff]

  def get_queryset(self):
    if self.request.user.is_staff:
      return Document.objects.all()
    return Document.objects.filter(owner=self.request.user)
```

### E. Helper dung lai de tranh sai sot

Co the tao helper dung chung cho toan project:

```python
def get_owned_object_or_404(model, user, **lookup):
  return get_object_or_404(model, owner=user, **lookup)
```

Su dung:

```python
obj = get_owned_object_or_404(Document, request.user, pk=pk)
```

## 3.7 5 loi hay gap khi code object-level permission

1. Tin `owner_id` tu request body.
2. Query object bang `pk` xong quen check owner.
3. Check quyen o GET nhung quen POST/PUT/DELETE.
4. Chi an nut tren UI, nhung backend khong check quyen.
5. Khong viet test user A truy cap object cua user B.

## 3.8 Test mau cho object-level permission

```python
def test_user_cannot_update_other_users_document(client, user_a, user_b, doc_of_b):
  client.force_login(user_a)
  resp = client.post(f"/documents/{doc_of_b.id}/update", {"title": "hack"})
  assert resp.status_code in (403, 404)
```

Chon 403 hay 404 theo policy:
- 404: an su ton tai cua object (thuong uu tien cho owner-only resource).
- 403: object ton tai nhung user khong du quyen.

## 4) CSRF va AJAX

- Form HTML phai co `{% csrf_token %}`.
- AJAX POST phai gui header `X-CSRFToken`.
- Dat CSRF setup global 1 cho toan bo app.

Mau jQuery:

```javascript
$.ajaxSetup({
  beforeSend: function (xhr, settings) {
    if (!(/^(GET|HEAD|OPTIONS|TRACE)$/.test(settings.type)) && !this.crossDomain) {
      xhr.setRequestHeader("X-CSRFToken", $.cookie("csrftoken"));
    }
  }
});
```

## 5) Rate limit endpoint nhay cam

Ap dung cho:
- Password reset
- Login (neu tu xay)
- Generate token
- OTP/scratch code

Mau cache-based throttle:

```python
key = f"token-gen:{request.META.get('REMOTE_ADDR', 'unknown')}:{request.user.id}"
cache.add(key, 0, timeout=300)
if cache.incr(key) > 10:
    return JsonResponse({"error": "Too many requests"}, status=429)
```

## 6) Validation va Mass Assignment

- Khong `Model(**request.POST)` truc tiep.
- Dung Form/Serializer co whitelist field.
- Dung `save(update_fields=[...])` khi co the de han che side effects.

## 7) Logging, Audit, Revision

- Action quan trong nen co audit log: ai, luc nao, hanh dong gi.
- Neu da dung revision system, dat comment ro rang cho moi hanh dong nhu generate token/remove token.

## 8) Response JSON chuan

Nen thong nhat format:

```json
{
  "ok": true,
  "data": {},
  "message": ""
}
```

Loi:

```json
{
  "ok": false,
  "error": "permission_denied"
}
```

## 9) Test toi thieu truoc khi release

1. Chua login goi endpoint POST -> bi chan.
2. User A khong the sua object cua user B.
3. POST thieu CSRF -> bi chan.
4. Input sai -> 400.
5. Vuot tan suat -> 429.
6. User bi khoa/mute -> 403 neu policy yeu cau.
7. Role admin/staff duoc phep dung nhu thiet ke.

## 10) Migration checklist (copy nhanh)

1. Tao route + view cho page update profile.
2. Tach action API nho (token, scratch, ...).
3. Them `login_required`/`LoginRequiredMixin` + `require_POST`.
4. Kiem tra object-level permission theo owner.
5. Bat CSRF cho form va AJAX.
6. Them throttle cho endpoint nhay cam.
7. Chuan hoa JSON response + ma loi.
8. Viet test auth/authz/csrf/rate-limit.

## 11) Anti-pattern can tranh

- Tin `user_id` tu client de cap nhat object.
- Dung GET de thay doi du lieu.
- Bo qua `require_POST` cho action endpoint.
- Khong check owner/permission o endpoint co `pk`.
- Tra stack trace/noi dung nhay cam ra response.

---

Neu ban muon, buoc tiep theo la tao 1 bo "template secure starter" gom:
- `views.py` (FBV + CBV secure samples)
- `urls.py` secure samples
- `tests/test_security.py` voi test auth/authz/csrf/rate-limit
