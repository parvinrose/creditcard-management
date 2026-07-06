from django.db import models
import uuid
from django.contrib.auth.models import User
from django.core.validators import RegexValidator

# ===============================
# Role Model with Choices
# ===============================
class Role(models.Model):
    ADMIN = "ADMIN"
    MANAGER = "MANAGER"
    CUSTOMER = "CUSTOMER"
    ROLE_CHOICES = [
        (ADMIN, "Admin"),
        (MANAGER, "Manager"),
        (CUSTOMER, "Customer"),
    ]

    name = models.CharField(max_length=50, choices=ROLE_CHOICES, unique=True)

    def __str__(self):
        return self.name


# ===============================
# Permission Model
# ===============================
class Permission(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


# ===============================
# Role-Permission Mapping
# ===============================
class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("role", "permission")

    def __str__(self):
        return f"{self.role.name} -> {self.permission.name}"


# ===============================
# Custom User Model
# ===============================
class CustomUser(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=256)
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username

    def is_admin(self):
        return self.role and self.role.name == Role.ADMIN


# ===============================
# Card Model
# ===============================


class Card(models.Model):
    CARD_TYPE_CHOICES = [
        ("VISA", "Visa"),
        ("MASTERCARD", "MasterCard"),
        ("AMEX", "American Express"),
    ]

    # -----------------------------
    # USER & CARD HOLDER
    # -----------------------------
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="cards")
    card_holder = models.CharField(max_length=150)

    # -----------------------------
    # CARD DETAILS (manual entry)
    # -----------------------------
    masked_number = models.CharField(max_length=19, help_text="Enter masked number manually, e.g., **** **** **** 1234")
    last4 = models.CharField(max_length=4, help_text="Enter last 4 digits manually")
    brand = models.CharField(max_length=20, choices=CARD_TYPE_CHOICES)

    # -----------------------------
    # EXPIRY
    # -----------------------------
    expiry_month = models.PositiveSmallIntegerField()
    expiry_year = models.PositiveSmallIntegerField()

    # -----------------------------
    # CREDIT LIMITS
    # -----------------------------
    credit_limit = models.PositiveIntegerField()
    used_limit = models.PositiveIntegerField(default=0)

    # -----------------------------
    # STATUS
    # -----------------------------
    is_blocked = models.BooleanField(default=False)
    token = models.CharField(max_length=256, blank=True, null=True)

    # -----------------------------
    # TIMESTAMPS
    # -----------------------------
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # -----------------------------
    # PROPERTIES
    # -----------------------------
    @property
    def available_credit(self):
        return self.credit_limit - self.used_limit

    def __str__(self):
        return f"{self.card_holder} - {self.brand} - {self.last4}"



# ===============================
# Transaction Model
# ===============================
class Transaction(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("SUCCESS", "Success"),
        ("FAILED", "Failed"),
    ]

    FRAUD_STATUS_CHOICES = [
        ("CLEAR", "Clear"),
        ("SUSPECT", "Suspect"),
        ("FRAUD", "Fraud"),
    ]

    CURRENCY_CHOICES = [
        ("USD", "USD"),
        ("EUR", "EUR"),
        ("INR", "INR"),
    ]
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="transactions")
    card = models.ForeignKey(Card, on_delete=models.CASCADE, related_name="transactions")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, choices=CURRENCY_CHOICES, default="USD")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    fraud_status = models.CharField(max_length=20, choices=FRAUD_STATUS_CHOICES, default="CLEAR")
    category = models.CharField(max_length=100, blank=True, null=True)
    reference = models.CharField(max_length=100, blank=True, null=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    fraud_reason = models.TextField(blank=True, null=True)
    metadata = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.id} - {self.card.card_holder} - {self.amount}"


# ===============================
# Fraud Log
# ===============================
class FraudLog(models.Model):
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name="fraud_logs")
    card = models.ForeignKey(Card, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    rule_triggered = models.CharField(max_length=200)
    detected_at = models.DateTimeField(auto_now_add=True)

    @property
    def transaction_id(self):
        return self.transaction.id

    def __str__(self):
        return f"Fraud {self.transaction.id} - {self.rule_triggered}"


# ===============================
# Audit Log
# ===============================
class AuditLog(models.Model):
    admin = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="audit_logs")
    action = models.CharField(max_length=200)
    card = models.ForeignKey(Card, on_delete=models.CASCADE, blank=True, null=True)
    old_value = models.TextField(blank=True, null=True)
    new_value = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.admin.username} - {self.action}"


# ===============================
# Notification
# ===============================
class Notification(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=200)
    message = models.TextField(blank=True, null=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.user.username}"


# ===============================
# API Log
# ===============================
class ApiLog(models.Model):
    endpoint = models.CharField(max_length=200)
    method = models.CharField(max_length=10)
    status_code = models.PositiveSmallIntegerField()
    response_time = models.FloatField(help_text="Time in ms")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.endpoint} - {self.status_code}"


# ===============================
# Error Log
# ===============================
class ErrorLog(models.Model):
    error_type = models.CharField(max_length=100)
    message = models.TextField()
    endpoint = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.error_type} - {self.endpoint}"


# ===============================
# Profile
# ===============================
class Profile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.phone}"


# ================================
# Empolyee
# ================================


class Employee(models.Model):
    # =====================================================
    # Employment Status
    # =====================================================
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"

    STATUS_CHOICES = (
        (ACTIVE, "Active"),
        (INACTIVE, "Inactive"),
    )

    # =====================================================
    # Core Relations
    # =====================================================
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="employee_profile"
    )

    role = models.ForeignKey(
        "Role",
        on_delete=models.PROTECT,
        related_name="employees"
    )

    # =====================================================
    # Employee Information
    # =====================================================
    employee_id = models.CharField(
        max_length=20,
        unique=True,
        db_index=True
    )

    full_name = models.CharField(
        max_length=100
    )

    email = models.EmailField(
        unique=True,
        db_index=True
    )

    phone_number = models.CharField(
        max_length=15,
        validators=[
            RegexValidator(
                regex=r'^\+?\d{10,15}$',
                message="Enter valid phone number"
            )
        ]
    )

    department = models.CharField(
        max_length=100
    )

    designation = models.CharField(
        max_length=100
    )

    employment_status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=ACTIVE
    )

    # =====================================================
    # Audit Fields
    # =====================================================
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    # =====================================================
    # Meta
    # =====================================================
    class Meta:
        db_table = "employees"
        ordering = ["employee_id"]

    # =====================================================
    # String Representation
    # =====================================================
    def __str__(self):
        return f"{self.employee_id} - {self.full_name}"

    # =====================================================
    # Helper Methods (RBAC Friendly)
    # =====================================================
    def is_admin(self):
        return self.role.name == "ADMIN"

    def is_manager(self):
        return self.role.name == "MANAGER"

    def is_staff(self):
        return self.role.name == "CUSTOMER"
    
