from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import models
from django.db.models import Sum
from .models import Transaction
from .models import Card  # Your Card model
from .models import Card, Transaction
from django.http import HttpResponse
from decimal import Decimal
from datetime import datetime
from .models import Notification
from django.http import HttpResponse
from django.http import HttpResponseForbidden
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from .utils import create_notification
from .models import FraudLog
from .models import AuditLog
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from .permissions import has_permission 
import uuid
import re
from django.http import JsonResponse
from .utils import send_notification_email
from django.core.mail import send_mail
from .models import Profile
from .models import Employee, Role

from django.views.decorators.csrf import csrf_exempt


from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from django.utils.timezone import now
from django.db.models import Avg
from .models import ApiLog, ErrorLog

from datetime import date
from django.db.models import Avg, Count


from .models import Employee


import csv



# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------



def home(request):
    """
    Homepage showing stats for logged-in users.
    Uses username string instead of CustomUser instance.
    """

    total_cards = 0
    last_txn = None
    outstanding = 0

    if request.user.is_authenticated:
        username = request.user.username  # get username as string

        # Filter cards by username
        cards = Card.objects.filter(user__username=username)
        total_cards = cards.count()

        # Filter transactions by username
        transactions = Transaction.objects.filter(user__username=username)
        last_txn = transactions.order_by("-created_at").first()

        # Use string directly for pending status
        # Replace "pending" with the actual value you store in DB for pending transactions
        outstanding = transactions.filter(status="pending").count()

    context = {
        "total_cards": total_cards,
        "last_txn": last_txn,
        "outstanding": outstanding,
    }

    return render(request, "card/home.html", context)

# -----------------------------
# REGISTER VIEW
# -----------------------------

def register_page(request):
    """
    Handles user registration.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')  # already logged in

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        # Validate input
        if not username or not email or not password or not confirm_password:
            messages.error(request, "All fields are required.")
            return redirect("register")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect("register")

        # Create the user
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()

        messages.success(request, "Registration successful! Please login.")
        return redirect("login")  # Redirect to login page

    return render(request, "card/register.html")



# =====================================================
# LOGIN VIEW
# =====================================================
@csrf_exempt   # use only if you are NOT using {% csrf_token %} in template
def login_page(request):
    """
    User Login View
    ----------------
    - Authenticates username & password
    - Creates session using Django auth
    """

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Authenticate user
        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            # Login success
            login(request, user)
            messages.success(request, "Login successful")
            return redirect("dashboard")   # make sure this URL exists
        else:
            # Login failed
            messages.error(request, "Invalid username or password")

    return render(request, "card/login.html")



# ---------------------------
# AUTH HELPER
# ---------------------------
def get_logged_user(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return User.objects.get(id=user_id)




def signup(request):
    if request.method == "POST":
        username = request.POST.get("username").strip()
        email = request.POST.get("email").strip()
        password = request.POST.get("password")

        # Username rule
        if not re.match(r'^[A-Za-z0-9_]{3,20}$', username):
            messages.error(request, "Username must be 3–20 characters (letters, numbers, underscore).")
            return redirect("signup")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("signup")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("signup")

        # Password rule (Django secure validation)
        try:
            validate_password(password)
        except ValidationError as e:
            for error in e.messages:
                messages.error(request, error)
            return redirect("signup")

        # Create user
        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Account created successfully. Please login.")
        return redirect("login")

    return render(request, "card/signup.html")



# =====================================================
# LOGOUT VIEW
# =====================================================
def logout_user(request):
    """
    Logs out the currently authenticated user
    and shows a logout confirmation page.
    """

    if request.user.is_authenticated:
        logout(request)
        messages.success(
            request,
            "You have been logged out successfully."
        )
    else:
        messages.info(
            request,
            "You are not logged in."
        )

    return render(request, "card/logout.html")


#  ------------------------------------------
# Dashboard
#-------------------------------------

def dashboard(request):
    """
    Dashboard values:
    - Total Spent
    - Available Credit
    - This Month
    - Last Payment
    - Cards list
    """

    # -----------------------------
    # DEFAULT VALUES
    # -----------------------------
    total_spent = 0
    month_spent = 0
    available_credit = 0
    last_payment = None
    unread_count = 0

    cards = []
    transactions = []

    # CURRENT DATE (needed for statement URL)
    now = timezone.now()

    # -----------------------------
    # AUTH USER
    # -----------------------------
    if request.user.is_authenticated:
        username = request.user.username

        # -----------------------------
        # CARDS
        # -----------------------------
        cards = Card.objects.filter(user__username=username)

        for card in cards:
            available_credit += card.available_credit

        # -----------------------------
        # TRANSACTIONS (SUCCESS ONLY)
        # -----------------------------
        transactions = Transaction.objects.filter(
            user__username=username,
            status="success"
        ).order_by("-created_at")

        # -----------------------------
        # TOTAL SPENT + MONTH SPENT
        # -----------------------------
        for tx in transactions:
            total_spent += tx.amount

            if tx.created_at.year == now.year and tx.created_at.month == now.month:
                month_spent += tx.amount

        # -----------------------------
        # LAST PAYMENT
        # -----------------------------
        if transactions:
            last_payment = transactions[0]

        # -----------------------------
        # NOTIFICATIONS
        # -----------------------------
        unread_count = Notification.objects.filter(
            user__username=username,
            is_read=False
        ).count()

    # -----------------------------
    # CONTEXT (VERY IMPORTANT)
    # -----------------------------
    context = {
        "total_spent": total_spent,
        "available_credit": available_credit,
        "month_spent": month_spent,
        "last_payment": last_payment,
        "cards": cards,
        "unread_count": unread_count,

        # ✅ REQUIRED FOR generate_statement URL
        "year": now.year,
        "month": now.month,
    }

    return render(request, "card/dashboard.html", context)



@login_required(login_url="login")
# ------------------------------------------------------
# Helper function to get currently logged-in user
# ------------------------------------------------------
def get_logged_user(request):
    if request.user.is_authenticated:
        return request.user
    return None

# ------------------------------------------------------
# Admin Panel View
# ------------------------------------------------------


def admin_panel(request):
    """
    Simple admin panel view without querying the database
    """
    # Example static data to display in the template (optional)
    context = {
        "users": [
            {"id": 1, "username": "Parvin", "email": "parvin@example.com", "role": "Admin", "is_active": True},
            {"id": 2, "username": "Vinoth", "email": "vinoth@example.com", "role": "User", "is_active": True},
        ],
        "roles": [
            {"id": 1, "name": "Admin", "description": "Full access"},
            {"id": 2, "name": "User", "description": "Limited access"},
        ],
        "permissions": [
            {"id": 1, "name": "view_users", "description": "Can view users"},
            {"id": 2, "name": "edit_users", "description": "Can edit users"},
        ]
    }

    # Render the template
    return render(request, "card/admin_panel.html", context)




# --------------------------------------------------
# CARD LIST
# --------------------------------------------------


def card_list(request):
    # If user is not logged in, show empty list (no error)
    if not request.user.is_authenticated:
        cards = []
    else:
        cards = Card.objects.filter(user=request.user)

    return render(request, "card/card_list.html", {"cards": cards})


# --------------------------------------------------
# SECURE CARD ADD
# --------------------------------------------------

def card_add(request):
    """
    Add a new card for the logged-in user.
    Auto-generates a 16-digit card number and last4.
    """
    if request.method == "POST":
        # -----------------------------
        # Get form data
        # -----------------------------
        card_holder = request.POST.get("card_holder")
        brand = request.POST.get("brand", "OTHER")
        expiry_month = request.POST.get("expiry_month")
        expiry_year = request.POST.get("expiry_year")
        credit_limit = request.POST.get("credit_limit", 50000)
        used_limit = request.POST.get("used_limit", 0)
        status = request.POST.get("status", "ACTIVE")
        is_blocked = bool(request.POST.get("is_blocked", False))
        token = request.POST.get("token", "")

        # -----------------------------
        # Generate a 16-digit card number
        # -----------------------------
        card_number = "4111" + uuid.uuid4().hex[:12]  # e.g., 4111xxxxxxxxxxxx

        # -----------------------------
        # Create the Card object
        # -----------------------------
        card = Card.objects.create(
            user=request.user,
            card_holder=card_holder,
            card_number=card_number,
            brand=brand,
            expiry_month=int(expiry_month),
            expiry_year=int(expiry_year),
            credit_limit=float(credit_limit),
            used_limit=float(used_limit),
            status=status,
            is_blocked=is_blocked,
            token=token
        )

        # -----------------------------
        # Masked number for display
        # -----------------------------
        masked_number = card.masked_number  # uses model property

        # -----------------------------
        # Render success message
        # -----------------------------
        return render(request, "cards/card_add.html", {
            "success": True,
            "card": card,
            "masked_number": masked_number,
        })

    # GET request → show empty form
    return render(request, "cards/card_add.html")
    



def card_list(request):
    cards = Card.objects.all()
    return render(request, "card/card_list.html", {"cards": cards})



def card_block(request, card_id):
    card = get_object_or_404(Card, id=card_id, user=request.user)

    if request.method == "POST":
        if not card.is_blocked:
            card.is_blocked = True
            card.save()
            messages.success(request, f"Card {card.masked_number} blocked successfully!")
        else:
            messages.info(request, f"Card {card.masked_number} is already blocked.")
        return redirect('dashboard')

    return render(request, 'card/block_card.html', {'card': card})



def card_delete(request, card_id):
    card = get_object_or_404(Card, id=card_id, user=request.user)

    if request.method == "POST":
        card.delete()
        messages.success(request, "Card deleted successfully.")
        return redirect("card_list")  # Your card list URL name

    return render(request, "card/card_delete.html", {"card": card})



# --------------------------------------------------
# MAKE PAYMENT
# --------------------------------------------------


def make_payment(request, card_id):
    card = get_object_or_404(Card, id=card_id)

    if request.method == "POST":
        amount = Decimal(request.POST.get("amount"))

        # create transaction
        txn = Transaction.objects.create(
            user=card.user,
            card=card,
            amount=amount,
            status=Transaction.STATUS_SUCCESS,
        )

        # update card
        card.used_limit += amount
        card.save()

        # 🎉 NOTIFICATIONS

        # 1. High transaction
        if amount > Decimal("5000"):
            create_notification(
                card.user,
                "High Transaction Alert",
                f"A high-value transaction of ₹{amount} was made."
            )

        # 2. Low credit (<10%)
        available = card.credit_limit - card.used_limit
        if available < (card.credit_limit * Decimal("0.10")):
            create_notification(
                card.user,
                "Low Credit Warning",
                f"Available credit on card ending {card.last4} is less than 10%."
            )

        return redirect("dashboard")

    return render(request, "card/make_payment.html", {"card": card})


def payment_success(request):
    """
    Payment Success Page
    Shows confirmation after successful payment
    """

    context = {
        "page_title": "Payment Successful",
    }

    return render(
        request,
        "card/payment_success.html",
        context
    )



def payment_failed(request, reason=None):
    """
    Payment Failed Page
    Shows failure message with optional reason
    """
    context = {
        "page_title": "Payment Failed",
        "reason": reason or "Possible reasons: Insufficient balance, network issue, or bank decline."
    }
    return render(
        request,
        "card/payment_failed.html",
        context
    )


# =====================================================
# TRANSACTION LIST
# =====================================================

def transaction_list(request):
    """
    Transaction list for logged-in user
    Uses username-based filtering (NO CustomUser instance)
    """

    username = request.user.username

    transactions = Transaction.objects.filter(
        user__username=username
    ).order_by("-created_at")

    context = {
        "transactions": transactions
    }

    return render(request, "card/transactions.html", context)



# =====================================================
# CREATE TRANSACTION
# =====================================================
def create_transaction(request):
    success = None
    error = None
    cards = Card.objects.filter(user=request.user, is_blocked=False)
    categories = [choice[0] for choice in Transaction.CATEGORY_CHOICES]

    if request.method == "POST":
        try:
            card_id = request.POST.get("card_id")
            amount = float(request.POST.get("amount"))
            category = request.POST.get("category")
            description = request.POST.get("description", "")

            # Validate card ownership
            card = Card.objects.get(id=card_id, user=request.user, is_blocked=False)

            # Generate transaction ID
            txn_id = uuid.uuid4().hex[:10]

            # -------------------
            # FRAUD CHECK
            # -------------------
            if amount > 50000:  # Example fraud rule
                FraudLog.objects.create(
                    transaction_id=txn_id,
                    card=card,
                    amount=amount,
                    rule_triggered="HIGH_AMOUNT_TRANSACTION"
                )

                send_mail(
                    subject="🚨 Fraud Alert",
                    message=f"""
Fraud Transaction Detected

Transaction ID: {txn_id}
Card: {card.masked_number}
Amount: ₹{amount}
Time: {timezone.now()}
""",
                    from_email="noreply@creditpay.com",
                    recipient_list=["admin@gmail.com"],
                    fail_silently=True
                )

                Transaction.objects.create(
                    user=request.user,
                    card=card,
                    amount=amount,
                    category=category,
                    status=Transaction.STATUS_FRAUD,
                    fraud_status=Transaction.FRAUD_FRAUD,
                    fraud_reason="Amount exceeds threshold"
                )

                error = "Transaction blocked due to suspected fraud!"
            else:
                # ✅ NORMAL TRANSACTION
                Transaction.objects.create(
                    user=request.user,
                    card=card,
                    amount=amount,
                    category=category,
                    status=Transaction.STATUS_SUCCESS
                )

                card.used_limit += amount
                card.save()

                success = f"Transaction of ₹{amount} Successful!"

        except Card.DoesNotExist:
            error = "Card not found or blocked"
        except ValueError:
            error = "Invalid amount entered"
        except Exception as e:
            error = f"Error: {str(e)}"

    return render(request, "card/create_transaction.html", {
        "cards": cards,
        "categories": categories,
        "success": success,
        "error": error
    })


# =====================================================
# TRANSACTION DETAIL
# =====================================================
def transaction_detail(request, pk):
    txn = get_object_or_404(Transaction, id=pk)
    return render(request, "card/transaction_detail.html", {
        "txn": txn
    })



# ==============================================
# PROFILE
# =======================================



def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    return render(request, "card/profile.html", {"profile": profile})


def profile_update(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        profile.username = request.POST.get("username")
        profile.email = request.POST.get("email")
        profile.phone = request.POST.get("phone")
        profile.address = request.POST.get("address")
        profile.save()
        return redirect("profile")

    return render(request, "card/profile_edit.html", {"profile": profile})




# ---------------- PDF Generation ----------------


def generate_statement_pdf(request, year, month):
    # Get first card for user
    card = Card.objects.filter(user=request.user).first()
    if not card:
        return HttpResponse("No card found for this user.")

    # Transactions for this card & month
    transactions = Transaction.objects.filter(
        card=card,
        created_at__year=year,
        created_at__month=month
    ).order_by("created_at")

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="statement_{year}_{month}.pdf"'

    pdf = SimpleDocTemplate(
        response,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle(
        name="TitleStyle",
        parent=styles["Heading1"],
        fontSize=22,
        alignment=1,
        textColor=colors.HexColor("#9D4EDD"),  # Light Purple
        spaceAfter=15
    )
    elements.append(Paragraph("Credit Card Monthly Statement", title_style))

    # User & Card info table
    card_data = [
        ["Card Holder", request.user.username],
        ["Card Number", card.masked_number],
        ["Brand", card.brand],
        ["Expiry", f"{card.expiry_month}/{card.expiry_year}"],
        ["Credit Limit", f"₹{card.credit_limit}"],
        ["Used Limit", f"₹{card.used_limit}"],
        ["Available Credit", f"₹{card.credit_limit - card.used_limit}"]
    ]

    card_table = Table(card_data, colWidths=[150, 300])
    card_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#F3C4FB")),   # light pink
        ("BACKGROUND", (0,1), (-1,-1), colors.HexColor("#F5F5F5")),  # light grey
        ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#7B2CBF")),
        ("TEXTCOLOR", (0,1), (-1,-1), colors.black),
        ("FONTNAME", (0,0), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,0), (-1,-1), 12),
        ("BOX", (0,0), (-1,-1), 1, colors.HexColor("#C77DFF")),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE")
    ]))
    elements.append(card_table)
    elements.append(Spacer(1, 20))

    # Transactions Table
    txn_data = [["Date", "Amount (₹)", "Status"]]
    for txn in transactions:
        txn_data.append([
            txn.created_at.strftime("%d-%m-%Y %H:%M"),
            f"{txn.amount}",
            txn.status
        ])

    txn_table = Table(txn_data, colWidths=[150, 150, 150])
    txn_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E5B8F4")),  # header: light purple
        ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#4A148C")),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,0), 12),
        ("BACKGROUND", (0,1), (-1,-1), colors.HexColor("#F8F9FA")),  # light grey rows
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("ALIGN", (1,1), (1,-1), "RIGHT"),
        ("ALIGN", (2,1), (2,-1), "CENTER"),
        ("BOX", (0,0), (-1,-1), 1, colors.HexColor("#C77DFF")),
    ]))
    elements.append(txn_table)

    pdf.build(elements)
    return response


#  notification


def create_notification(user, title, message):
    # Save in DB
    notification = Notification.objects.create(
        user=user,
        title=title,
        message=message
    )

    # Send Email instantly
    send_notification_email(user, title, message)

    return notification


def notifications(request):
    notes = Notification.objects.filter(user=request.user).order_by('-created_at')

    unread_count = notes.filter(is_read=False).count()

    return render(request, "card/notifications.html", {
        "notifications": notes,
        "unread_count": unread_count,
    })


def mark_notification(request, note_id):
    note = get_object_or_404(
        Notification,
        id=note_id,
        user=request.user
    )
    note.is_read = True
    note.save()
    return redirect("notifications")


#  ------- webscoket    notification  ----------


from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Notification

def send_notification(user, title, message):
    Notification.objects.create(
        user=user,
        title=title,
        message=message
    )

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"user_{user.id}",
        {
            "type": "new_notification",
            "message": message
        }
    )



# ------------  Audit Log --------------



def audit_logs(request):
    """
    Admin மட்டும் audit logs பார்க்க முடியும்
    """
    if not has_permission(request.user, 'can_view_audit_logs'):
        messages.error(request, "Permission denied")
        return redirect('dashboard')

    logs = AuditLog.objects.all().order_by('-timestamp')
    return render(request, 'card/audit_logs.html', {'logs': logs})



# ------------------------ Fraud log  ------------------

def fraud_logs(request):
    """
    Display all fraud logs
    """
    logs = FraudLog.objects.all().order_by("-detected_at")

    return render(
        request,
        "card/fraudlog.html",
        {
            "logs": logs
        }
    )



#  -------------------------  Analystics ---------------------


def analytics_dashboard(request):
    # Monthly spending
    monthly_data = (
        Transaction.objects
        .filter(status="SUCCESS")
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(
            total_spent=Sum("amount"),
            txn_count=Count("id")
        )
        .order_by("month")
    )

    # Category-wise
    category_data = (
        Transaction.objects
        .filter(status="SUCCESS")
        .values("category")
        .annotate(total=Sum("amount"))
    )

    # Credit utilization
    cards = Card.objects.all()
    total_limit = sum(c.credit_limit for c in cards)
    total_used = sum(c.used_limit for c in cards)
    utilization = round((total_used / total_limit) * 100, 2) if total_limit else 0

    return render(request, "card/analytics.html", {
        "monthly_data": monthly_data,
        "category_data": category_data,
        "utilization": utilization,
    })




#  ----------- system health ---------------


def system_health(request):
    today = now().date()

    total_requests = ApiLog.objects.filter(created_at__date=today).count()
    avg_response = ApiLog.objects.aggregate(avg=Avg("response_time"))["avg"] or 0
    error_count = ErrorLog.objects.filter(created_at__date=today).count()

    if error_count == 0:
        status = "🟢 Healthy"
    elif error_count < 5:
        status = "🟡 Warning"
    else:
        status = "🔴 Critical"

    return render(request, "card/system_health.html", {
        "total_requests": total_requests,
        "avg_response": round(avg_response, 2),
        "error_count": error_count,
        "status": status
    })





def export_pdf(request):
    # ----------------------------------
    # HTTP Response
    # ----------------------------------
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="analytics.pdf"'

    # ----------------------------------
    # PDF Document
    # ----------------------------------
    doc = SimpleDocTemplate(
        response,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    elements = []

    # ----------------------------------
    # Custom Styles (Colors)
    # ----------------------------------
    title_style = ParagraphStyle(
        name="TitleStyle",
        parent=styles["Title"],
        textColor=colors.HexColor("#9D4EDD"),  # light purple
        alignment=1,
        fontSize=22
    )

    label_style = ParagraphStyle(
        name="LabelStyle",
        parent=styles["Normal"],
        textColor=colors.HexColor("#4A148C"),
        fontSize=12
    )

    # ----------------------------------
    # Title
    # ----------------------------------
    elements.append(Paragraph("Analytics Summary", title_style))
    elements.append(Spacer(1, 10))

    elements.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
        styles["Normal"]
    ))

    elements.append(Spacer(1, 20))

    # ----------------------------------
    # Analytics Summary Table
    # ----------------------------------
    analytics_data = [
        ["Metric", "Value"],
        ["Monthly Spending", "₹ 50,000"],
        ["Total Transactions", "120"],
        ["Credit Utilization", "5.04 %"],
        ["Average Transaction", "₹ 416.67"],
    ]

    analytics_table = Table(analytics_data, colWidths=[220, 220])
    analytics_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F3C4FB")),  # light pink
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#7B2CBF")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F5F5F5")),  # light grey
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.black),

        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("FONTSIZE", (0, 0), (-1, -1), 12),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#C77DFF")),
    ]))

    elements.append(analytics_table)
    elements.append(Spacer(1, 25))

    # ----------------------------------
    # Notes / Footer Section
    # ----------------------------------
    elements.append(Paragraph(
        "<b>Notes</b><br/>"
        "• This report provides a high-level analytics overview.<br/>"
        "• Values are system-generated and for reference only.<br/>"
        "• Designed for internal credit card monitoring.",
        label_style
    ))

    # ----------------------------------
    # Build PDF
    # ----------------------------------
    doc.build(elements)

    return response



import csv
from django.http import HttpResponse

def export_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="analytics.csv"'

    writer = csv.writer(response)
    writer.writerow(["Metric", "Value"])
    writer.writerow(["Monthly Spending", "50000"])
    writer.writerow(["Transactions", "120"])
    writer.writerow(["Credit Utilization", "5.04%"])

    return response


#------ admin dashboard -----------


def admin_dashboard(request):
    today = now().date()

    # Total API requests today
    total_requests = ApiLog.objects.filter(
        created_at__date=today
    ).count()

    # Average response time
    avg_response = ApiLog.objects.aggregate(
        avg=Avg("response_time")
    )["avg"] or 0

    # Error count today
    error_count = ErrorLog.objects.filter(
        created_at__date=today
    ).count()

    # System status logic
    if error_count == 0:
        system_status = "🟢 Healthy"
    elif error_count < 5:
        system_status = "🟡 Warning"
    else:
        system_status = "🔴 Critical"

    context = {
        "total_requests": total_requests,
        "avg_response": round(avg_response, 2),
        "error_count": error_count,
        "status": system_status,
    }

    return render(request, "card/admin_dashboard.html", context)



# ====================
#  empolyees
# =====================



@login_required
def employee_list(request):
    employees = Employee.objects.select_related("user", "role")
    return render(request, "card/employee_list.html", {
        "employees": employees
    })


def employee_create(request):
    if request.method == "POST":

        user = request.user  # no dropdown, logged-in user

        # ROLE (AUTO CREATE)
        role_name = request.POST.get("role")
        role, _ = Role.objects.get_or_create(name=role_name)

        employee_data = {
            "role": role,
            "employee_id": request.POST.get("employee_id"),
            "full_name": request.POST.get("full_name"),
            "email": request.POST.get("email"),
            "phone_number": request.POST.get("phone_number"),
            "department": request.POST.get("department"),
            "designation": request.POST.get("designation"),
            "employment_status": request.POST.get("employment_status"),
        }

        # 🔥 THIS LINE FIXES THE ERROR
        Employee.objects.update_or_create(
            user=user,
            defaults=employee_data
        )

        return redirect("employee_list")

    return render(request, "card/employee_form.html")




@login_required
def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == "POST":
        employee.full_name = request.POST.get("full_name")
        employee.email = request.POST.get("email")
        employee.phone = request.POST.get("phone")
        employee.department = request.POST.get("department")
        employee.designation = request.POST.get("designation")

        employee.save()
        messages.success(request, "Employee updated successfully")
        return redirect("employee_list")

    return render(request, "card/employee_update.html", {
        "employee": employee
    })




# =========================
# EMPLOYEE DEACTIVATE ✅
# =========================
@login_required
def employee_deactivate(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    employee.is_active = False
    employee.save()
    return redirect("employee_list")


