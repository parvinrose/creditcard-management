# ===========================================================
# card/utils.py
# Helper Functions for Payment, Card Utilities & Notifications
# ===========================================================

import random
import time
import re
from typing import Literal

from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User

from .models import Notification


# -----------------------------------------------------------
# 📧 Email Notification
# -----------------------------------------------------------

def send_notification_email(user: User, title: str, message: str) -> None:
    """
    Send email notification to user (if email exists).
    """
    if not user or not user.email:
        return

    send_mail(
        subject=title,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


# -----------------------------------------------------------
# 🔔 In-App Notification
# -----------------------------------------------------------

def create_notification(user: User, title: str, message: str) -> Notification:
    """
    Create in-app notification for a user.
    """
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        is_read=False,
    )


def notify_user(user: User, title: str, message: str) -> None:
    """
    Send BOTH:
    - In-app notification
    - Email notification
    """
    create_notification(user, title, message)
    send_notification_email(user, title, message)


# -----------------------------------------------------------
# 💳 Payment Simulation
# -----------------------------------------------------------

def simulate_payment() -> Literal["SUCCESS", "FAILED"]:
    """
    Simulate real-world payment gateway behavior.

    Flow:
    - Initial status: PENDING
    - Network delay: 1 second
    - Random result: SUCCESS or FAILED
    """
    time.sleep(1)  # simulate gateway delay
    return random.choice(["SUCCESS", "FAILED"])


# -----------------------------------------------------------
# 🔢 Card Utilities
# -----------------------------------------------------------

def digits_only(number: str) -> str:
    """
    Extract only digits from input string.
    Example: '4111-2222-3333-4444' → '4111222233334444'
    """
    return re.sub(r"\D", "", number)


def mask_card_number(number: str) -> str:
    """
    Mask card number for secure display.

    Example:
    Input  : 4111222233334444
    Output : XXXX XXXX XXXX 4444
    """
    digits = digits_only(number)

    if len(digits) < 4:
        return digits

    return f"XXXX XXXX XXXX {digits[-4:]}"


def detect_brand_from_pan(number: str) -> str:
    """
    Detect card brand from PAN number.

    Returns:
    VISA | MC | AMEX | DISC | OTHER
    """
    digits = digits_only(number)

    if digits.startswith("4"):
        return "VISA"
    elif digits.startswith(("51", "52", "53", "54", "55")):
        return "MC"
    elif digits.startswith(("34", "37")):
        return "AMEX"
    elif digits.startswith("6"):
        return "DISC"
    return "OTHER"
