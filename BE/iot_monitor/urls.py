"""
URL configuration for iot_monitor project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
import os

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from station import views
from station.api import auth as api_auth
from station.api import app_info as api_app_info
from station.api import config as api_config
from station.api import stations as api_stations

urlpatterns = [
    path('admin/', admin.site.urls),

    # ── REST API v1 ───────────────────────────────────────
    path('api/v1/app-info/',         api_app_info.AppInfoView.as_view(),        name='api-app-info'),
    path('api/v1/config/',           api_config.ClientConfigView.as_view(),     name='api-config'),
    path('api/v1/auth/login/',       api_auth.LoginView.as_view(),              name='api-auth-login'),
    path('api/v1/auth/me/',          api_auth.MeView.as_view(),                 name='api-auth-me'),
    path('api/v1/auth/refresh/',     api_auth.RefreshView.as_view(),            name='api-auth-refresh'),
    path('api/v1/auth/logout/',      api_auth.LogoutView.as_view(),             name='api-auth-logout'),
    path('api/v1/stations/',              api_stations.StationsListCreateView.as_view(),  name='api-stations-list'),
    path('api/v1/stations/map/',          api_stations.StationsMapView.as_view(),          name='api-stations-map'),
    path('api/v1/stations/<int:pk>/',     api_stations.StationDetailView.as_view(),        name='api-stations-detail'),

    path('', views.DashboardView.as_view(), name='dashboard'),
    path('monitor/', views.MonitorView.as_view(), name='monitor'),
    path('monitor/stations/', views.StationsDashboardView.as_view(), name='stations-dashboard'),
    path('monitor/map/', views.StationsMapView.as_view(), name='stations-map'),
    path('stations/', views.StationListCopyView.as_view(), name='station-list-page'),
    path('stations-legacy/', views.StationListView.as_view(), name='station-list-legacy'),
    path('stations/add/', views.StationCreateView.as_view(), name='station-add'),
    path('stations/<int:pk>/edit/', views.StationUpdateView.as_view(), name='station-edit'),
    path('stations/<int:pk>/delete/', views.StationDeleteView.as_view(), name='station-delete'),
    path('stations/<int:pk>/sensors/', views.StationSensorConfigView.as_view(), name='station-sensor-config'),
    path('stations/<int:pk>/workbench/', views.StationWorkbenchView.as_view(), name='station-workbench'),
    path('stations/<int:pk>/workbench/embed/', views.StationWorkbenchEmbedView.as_view(), name='station-workbench-embed'),
    path('stations/<int:pk>/readings/', views.StationReadingsView.as_view(), name='station-readings'),
    path('stations/<int:pk>/readings/export-api/', views.StationReadingsExportApiView.as_view(), name='station-readings-export-api'),
    path('stations/<int:pk>/cmd/', views.StationCmdView.as_view(), name='station-cmd'),
    path('interpolation-tables/', views.InterpolationTableListView.as_view(), name='interpolation-tables'),
    path('interpolation-tables/upload/', views.InterpolationTableUploadView.as_view(), name='interpolation-upload'),
    path('interpolation-tables/<int:table_id>/download/', views.InterpolationTableDownloadView.as_view(), name='interpolation-download'),
    path('interpolation-tables/<int:table_id>/delete/', views.InterpolationTableDeleteView.as_view(), name='interpolation-delete'),
    path('interpolation-tables/<int:table_id>/reimport/', views.InterpolationTableReimportView.as_view(), name='interpolation-reimport'),
    path('calculated-values/', views.CalculatedValueListView.as_view(), name='calculated-values'),
    path('calculated-values/add-turbine/', views.AddTurbineUnitView.as_view(), name='calculated-add-turbine'),
    path('calculated-values/delete-turbine/<int:pk>/', views.DeleteTurbineUnitView.as_view(), name='calculated-delete-turbine'),
    path('calculated-values/add-rain/', views.AddRainStationView.as_view(), name='calculated-add-rain'),
    path('calculated-values/delete-rain/<int:pk>/', views.DeleteRainStationView.as_view(), name='calculated-delete-rain'),
    path('project-settings/', views.ProjectSettingsView.as_view(), name='project-settings'),
    path('project-settings/rainfall-reset/<int:station_id>/manual/', views.RainfallResetManualView.as_view(), name='rainfall-reset-manual'),
    path('project-settings/auto-reset/<int:station_id>/manual/', views.AutoResetManualView.as_view(), name='auto-reset-manual'),
    path('api/stations/<int:station_id>/sensors/', views.StationSensorApiView.as_view(), name='api-station-sensors'),
    path('api/stations/<int:station_id>/latest/', views.StationLatestDataApiView.as_view(), name='api-station-latest'),
    path('api/chart/series/', views.ChartSeriesApiView.as_view(), name='api-chart-series'),
    path('accounts/profile/', views.UserProfileView.as_view(), name='profile'),
    path('accounts/login/', views.UserLoginView.as_view(), name='login'),
    path('accounts/logout/', views.UserLogoutView.as_view(), name='logout'),

    # ── Reports ───────────────────────────────────────────────
    path('reports/legal/', views.LegalReportView.as_view(), name='reports-legal'),
    path('reports/data-table/', views.DataTableReportView.as_view(), name='reports-data-table'),
    path('reports/sensor-data/', views.SensorDataReportView.as_view(), name='reports-sensor-data'),
    path('api/reports/data/', views.ReportDataApiView.as_view(), name='api-reports-data'),
    path('api/reports/sensor-series/', views.SensorSeriesApiView.as_view(), name='api-reports-sensor-series'),

    # ── Data Transmission ─────────────────────────────────────
    path('data-transmission/', views.DataTransmissionListView.as_view(), name='data-transmission'),
    path('data-transmission/status/', views.DataTransmissionStatusView.as_view(), name='data-transmission-status'),
    path('data-transmission/create/', views.data_transmission_create, name='data-transmission-create'),
    path('data-transmission/<int:pk>/update/', views.data_transmission_update, name='data-transmission-update'),
    path('data-transmission/<int:pk>/delete/', views.data_transmission_delete, name='data-transmission-delete'),
    path('data-transmission/<int:transmission_id>/factor/create/', views.factor_create, name='data-transmission-factor-create'),
    path('data-transmission/<int:transmission_id>/factor/<int:factor_id>/update/', views.factor_update, name='data-transmission-factor-update'),
    path('data-transmission/<int:transmission_id>/factor/<int:factor_id>/delete/', views.factor_delete, name='data-transmission-factor-delete'),
    path('data-transmission/<int:transmission_id>/factor/<int:factor_id>/symbol/', views.factor_update_symbol, name='data-transmission-factor-symbol'),
    path('data-transmission/<int:pk>/logs/', views.data_transmission_logs, name='data-transmission-logs'),
    path('data-transmission/<int:pk>/backfill/', views.data_transmission_backfill, name='data-transmission-backfill'),
    path('data-transmission/<int:pk>/sessions/', views.transmission_sessions, name='data-transmission-sessions'),
    path('data-transmission/session/<int:session_pk>/retry/', views.transmission_session_retry, name='data-transmission-session-retry'),

    # ── Notifications ─────────────────────────────────────
    path('notifications/', views.NotificationListView.as_view(), name='notifications'),
    path('notifications/<int:pk>/read/', views.NotificationMarkReadView.as_view(), name='notification-mark-read'),
    path('notifications/read-all/', views.NotificationMarkAllReadView.as_view(), name='notification-mark-all-read'),
    path('notifications/dropdown/', views.NotificationDropdownApiView.as_view(), name='notification-dropdown-api'),

    # ── Operation Plan ─────────────────────────────────────
    path('operation-plan/', views.OperationPlanListView.as_view(), name='operation-plan'),
    path('operation-plan/save/', views.OperationPlanSaveView.as_view(), name='operation-plan-save'),
    path('operation-plan/<int:pk>/delete/', views.OperationPlanDeleteView.as_view(), name='operation-plan-delete'),

    # ── Alert Rules ───────────────────────────────────────
    path('alert-rules/', views.AlertRuleListView.as_view(), name='alert-rules'),
    path('alert-rules/create/', views.AlertRuleCreateView.as_view(), name='alert-rule-create'),
    path('alert-rules/<int:pk>/update/', views.AlertRuleUpdateView.as_view(), name='alert-rule-update'),
    path('alert-rules/<int:pk>/delete/', views.AlertRuleDeleteView.as_view(), name='alert-rule-delete'),
    path('api/alert-rules/source-search/', views.AlertRuleSourceSearchView.as_view(), name='alert-rule-source-search'),

    # ── Watershed Zones ──────────────────────────────────────
    path('api/watershed/', views.WatershedZoneApiView.as_view(), name='api-watershed-list'),
    path('api/watershed/<int:pk>/', views.WatershedZoneDetailApiView.as_view(), name='api-watershed-detail'),
    path('api/watershed/<int:pk>/weather/', views.WeatherForecastApiView.as_view(), name='api-watershed-weather'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    # Production: serve firmware file trực tiếp qua Django để ESP có thể download
    # (chỉ expose thư mục firmware, không expose toàn bộ media)
    from django.views.static import serve
    from django.urls import re_path
    urlpatterns += [
        re_path(
            r'^media/firmware/(?P<path>.+)$',
            serve,
            {'document_root': os.path.join(settings.MEDIA_ROOT, 'firmware')},
        ),
    ]
