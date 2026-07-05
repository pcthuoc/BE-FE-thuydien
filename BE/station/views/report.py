from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView


class LegalReportView(LoginRequiredMixin, TemplateView):
    template_name = "reports/legal.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["segment"] = "reports-legal"
        return ctx


class DataTableReportView(LoginRequiredMixin, TemplateView):
    template_name = "reports/data_table.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["segment"] = "reports-data-table"
        return ctx


class SensorDataReportView(LoginRequiredMixin, TemplateView):
    template_name = "reports/sensor_data.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["segment"] = "reports-sensor-data"
        return ctx
