from django.contrib import admin
from .models import (
    Role, Permission, RolePermission,
    CustomUser,                                                                                    
    Card,
    Transaction,
    FraudLog,
    AuditLog,
    Notification,
    Profile,
    Employee,
)

from .models import ApiLog, ErrorLog


# ---------------------------
# Role admin
# ---------------------------
@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("id", "name")  # show ID and Role name
    search_fields = ("name",)      # allow search by name

# ---------------------------
# Permission admin
# ---------------------------
@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)

# ---------------------------
# RolePermission admin
# ---------------------------
@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ("id", "role", "permission")
    list_filter = ("role",)
    search_fields = ("permission__name",)

# ---------------------------
# User admin
# ---------------------------
@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ("id", "username", "email", "role", "is_active")
    list_filter = ("role", "is_active")
    search_fields = ("username", "email")
    ordering = ("id",)


# =====================================================
# CARD
# =====================================================

@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "card_holder",
        "masked_number",
        "last4",
        "brand",
        "expiry_month",
        "expiry_year",
        "credit_limit",
        "used_limit",
        "available_credit",
        "is_blocked",
    )

    readonly_fields = (
        "available_credit",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        ("Card Owner", {
            "fields": ("user", "card_holder")
        }),
        ("Card Details", {
            "fields": ("masked_number", "last4", "brand")
        }),
        ("Expiry", {
            "fields": ("expiry_month", "expiry_year")
        }),
        ("Limits", {
            "fields": ("credit_limit", "used_limit")
        }),
        ("Status", {
            "fields": ("is_blocked", "token")
        }),
        ("System Info", {
            "fields": ("created_at", "updated_at")
        }),
    )


# =====================================================
# TRANSACTION
# =====================================================

from django.contrib import admin
from .models import Transaction

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    # Columns displayed in the admin list view
    list_display = (
        "id",
        "user",
        "card",
        "amount",
        "currency",
        "status",
        "fraud_status",
        "category",
        "ip_address",
        "location",
        "created_at",
    )

    # Filters in the right sidebar
    list_filter = (
        "status",
        "fraud_status",
        "currency",
        "category",
        "created_at",
    )

    # Searchable fields
    search_fields = (
        "id",
        "user__username",
        "card__last4",
        "reference",
        "ip_address",
    )

    # Fields that are read-only in the admin form
    readonly_fields = (
        "created_at",
        "fraud_reason",
    )

    # Default ordering
    ordering = ("-created_at",)

    # Grouping fields in the admin form
    fieldsets = (
        ("Transaction Details", {
            "fields": (
                "user",
                "card",
                "amount",
                "currency",
                "category",
                "status",
            )
        }),
        ("Fraud Detection", {
            "fields": (
                "fraud_status",
                "fraud_reason",
            )
        }),
        ("Client Info", {
            "fields": (
                "ip_address",
                "location",
            )
        }),
        ("System Data", {
            "fields": (
                "reference",
                "metadata",
                "created_at",
            )
        }),
    )


# =====================================================
# FRAUD LOG
# =====================================================


@admin.register(FraudLog)
class FraudLogAdmin(admin.ModelAdmin):
    # Columns displayed in the admin list view
    list_display = (
        "transaction_id",
        "card",
        "amount",
        "rule_triggered",
        "detected_at",
    )

    # Filters in the right sidebar
    list_filter = (
        "rule_triggered",
        "detected_at",
    )

    # Searchable fields
    search_fields = (
        "transaction_id",
        "card__last4",
        "rule_triggered",
    )

    # Fields that are read-only in the admin form
    readonly_fields = (
        "transaction_id",
        "card",
        "amount",
        "rule_triggered",
        "detected_at",
    )

    # Default ordering
    ordering = ("-detected_at",)

    # Grouping fields in the admin form
    fieldsets = (
        ("🧾 Transaction Info", {
            "fields": (
                "transaction_id",
                "card",
                "amount",
            )
        }),
        ("🚨 Fraud Details", {
            "fields": (
                "rule_triggered",
                "detected_at",
            )
        }),
    )


# =====================================================
# AUDIT LOG
# =====================================================

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "admin",
        "action",
        "card",
        "old_value",
        "new_value",
        "timestamp",
    )

    list_filter = ("action", "timestamp")
    search_fields = ("admin__username", "card__last4")
    readonly_fields = ("timestamp",)


# =====================================================
# NOTIFICATION
# =====================================================

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "title",
        "is_read",
        "created_at",
    )

    list_filter = ("is_read", "created_at")
    search_fields = ("user__username", "title")
    readonly_fields = ("created_at",)


#  --------- api log --------------


@admin.register(ApiLog)
class ApiLogAdmin(admin.ModelAdmin):
    list_display = (
        "endpoint",
        "method",
        "status_code",
        "response_time",
        "created_at",
    )

    readonly_fields = ("created_at",)

# ------------ Error log  ---------------


@admin.register(ErrorLog)
class ErrorLogAdmin(admin.ModelAdmin):
    list_display = ("error_type", "endpoint", "created_at")
    list_filter = ("error_type", "created_at")
    search_fields = ("message", "endpoint")
    readonly_fields = ("created_at",)



@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone")
    search_fields = ("user__username", "user__email", "phone")
    list_filter = ("user",)


#=======================
# Employee
# ======================

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    # -----------------------------------------
    # LIST PAGE SETTINGS
    # -----------------------------------------
    list_display = (
        "employee_id",
        "full_name",
        "email",
        "phone_number",
        "department",
        "designation",
        "employment_status",
        "role",
        "user",
        "created_at",
    )

    list_filter = (
        "employment_status",
        "department",
        "designation",
        "role",
        "created_at",
    )

    search_fields = (
        "employee_id",
        "full_name",
        "email",
        "phone_number",
        "user__username",
    )

    ordering = ("employee_id",)

    # -----------------------------------------
    # READ-ONLY FIELDS
    # -----------------------------------------
    readonly_fields = (
        "created_at",
        "updated_at",
    )

    # -----------------------------------------
    # FORM LAYOUT (ADMIN PAGE)
    # -----------------------------------------
    fieldsets = (
        ("User & Role", {
            "fields": (
                "user",
                "role",
            )
        }),
        ("Employee Details", {
            "fields": (
                "employee_id",
                "full_name",
                "email",
                "phone_number",
            )
        }),
        ("Work Information", {
            "fields": (
                "department",
                "designation",
                "employment_status",
            )
        }),
        ("Audit Information", {
            "fields": (
                "created_at",
                "updated_at",
            )
        }),
    )


