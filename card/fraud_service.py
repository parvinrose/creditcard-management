from datetime import timedelta
from django.utils import timezone

from .models import Transaction, FraudLog

# =====================================================
# FRAUD RULE CONSTANTS
# =====================================================

HIGH_AMOUNT = 5000          # Amount threshold
TIME_WINDOW_MIN = 10        # Time window in minutes
HIGH_TXN_COUNT = 3          # Number of transactions


# =====================================================
# FRAUD EVALUATION FUNCTION
# =====================================================

def evaluate_fraud(transaction: Transaction) -> bool:
    """
    Returns:
        True  -> Transaction is SAFE
        False -> Transaction is FRAUD
    """

    now = timezone.now()

    # Fetch recent transactions for the same card
    recent_txns = Transaction.objects.filter(
        card=transaction.card,
        created_at__gte=now - timedelta(minutes=TIME_WINDOW_MIN),
    )

    # =================================================
    # RULE 1: Multiple High-Value Transactions
    # =================================================

    high_txns = recent_txns.filter(amount__gte=HIGH_AMOUNT)

    if high_txns.count() >= HIGH_TXN_COUNT:
        transaction.fraud_status = Transaction.FRAUD_FRAUD
        transaction.fraud_reason = (
            f"{high_txns.count()} high-value transactions "
            f"within {TIME_WINDOW_MIN} minutes"
        )
        transaction.save(update_fields=["fraud_status", "fraud_reason"])

        FraudLog.objects.create(
            user=transaction.user,
            transaction=transaction,
            rule_triggered="HIGH_VALUE_MULTIPLE",
        )

        return False

    # =================================================
    # SAFE TRANSACTION
    # =================================================

    transaction.fraud_status = Transaction.FRAUD_SAFE
    transaction.fraud_reason = ""
    transaction.save(update_fields=["fraud_status", "fraud_reason"])

    return True
