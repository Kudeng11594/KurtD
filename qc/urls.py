from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="registration/login.html"),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(next_page="/login/"),
        name="logout",
    ),
    path("detect/field/", views.field_detect, name="field_detect"),
    path("detect/field/<int:sample_id>/", views.field_result, name="field_result"),
    path("detect/lab/", views.lab_batch_list, name="lab_batch_list"),
    path("detect/lab/create/", views.lab_batch_create, name="lab_batch_create"),
    path("detect/lab/<int:batch_id>/", views.lab_batch_detail, name="lab_batch_detail"),
    path(
        "detect/lab/<int:batch_id>/sample/<int:sample_id>/",
        views.lab_sample_form,
        name="lab_sample_form",
    ),
    path("samples/", views.sample_list, name="sample_list"),
    path("samples/<int:sample_id>/", views.sample_detail, name="sample_detail"),
    path("reports/", views.report_list, name="report_list"),
    path("reports/<int:report_id>/", views.report_detail, name="report_detail"),
]
