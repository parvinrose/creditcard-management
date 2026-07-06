# card/urls.py
from django.urls import path
from . import views
from .views import analytics_dashboard

urlpatterns = [
    # Home
    path("", views.home, name="home"),

    # ======================
    # Authentication
    # ======================
    path("register/", views.register_page, name="register"),
    path("login/", views.login_page, name="login"),
    path("signup/", views.signup, name="signup"),
    path("logout/", views.logout_user, name="logout"),

    # ======================
    # User Dashboard
    # ======================
    path("dashboard/", views.dashboard, name="dashboard"),
    path("admin-panel/", views.admin_panel, name="admin_panel"),

    # ======================
    # Card Management
    # ======================
    path("cards/", views.card_list, name="card_list"),
    path("cards/add/", views.card_add, name="card_add"),
    path("cards/delete/<int:card_id>/", views.card_delete, name="card_delete"),
    path("card/block/<int:card_id>/", views.card_block, name="card_block"),

    # ======================
    # Transactions
    # ======================
    path("transactions/", views.transaction_list, name="transactions"),
    path("transactions/create/", views.create_transaction, name="create_transaction"),
    path("transactions/<int:pk>/", views.transaction_detail, name="transaction_detail"),


    # ======================
    # Profile
    # ======================

    
    path("profile/", views.profile_view, name="profile"),
    path("profile/edit/", views.profile_update, name="profile_edit"),

    # ======================
    # Payments
    # ======================
    path("payment/make/<int:card_id>/", views.make_payment, name="make_payment"),
    path("payment/success/", views.payment_success, name="payment_success"),
    path("payment/failed/", views.payment_failed, name="payment_failed"),

    # ======================
    # Statements & Reports
    # ======================
    path(
        "generate-statement/<int:year>/<int:month>/",
        views.generate_statement_pdf,
        name="generate_statement",
    ),

    # ======================
    # Notifications
    # ======================
    path("notifications/", views.notifications, name="notifications"),
    path("notifications/read/<int:note_id>/",views.mark_notification,name="mark_notification",),

    # ======================
    # Audit & Fraud Logs
    # ======================
    path("audit-logs/", views.audit_logs, name="audit_logs"),
    path("fraud-logs/", views.fraud_logs, name="fraud_logs"),

    # ======================
    # Analytics & Monitoring
    # ======================
    path("analytics/", analytics_dashboard, name="analytics"),
    path("system-health/", views.system_health, name="system_health"),

    # ======================
    # Export
    # ======================
    path("export/pdf/", views.export_pdf, name="export_pdf"),
    path("export/csv/", views.export_csv, name="export_csv"),

    # ======================
    # Admin Dashboard
    # ======================
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),

    # =====================
    # Empolyees
    # =====================
    path("employees/", views.employee_list, name="employee_list"),
    path("employees/add/", views.employee_create, name="employee_create"),
    path("employees/<int:pk>/edit/", views.employee_update, name="employee_update"),
    path("employees/<int:pk>/deactivate/", views.employee_deactivate, name="employee_deactivate"),
]



