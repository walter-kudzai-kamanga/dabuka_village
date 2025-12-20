from abc import ABC, abstractmethod
from typing import Dict


# -------------------------
# Base Processor
# -------------------------
class BasePaymentProcessor(ABC):
    """
    Abstract class for all payment processors.
    """

    @abstractmethod
    def charge(self, payload: Dict):
        """
        Process a payment attempt.
        """
        pass

    @abstractmethod
    def refund(self, payload: Dict):
        """
        Refund a payment.
        """
        pass


# -------------------------
# Cash Processor
# -------------------------
class CashProcessor(BasePaymentProcessor):
    def charge(self, payload: Dict):
        return {"status": "completed", "reference": payload.get("transaction_ref")}

    def refund(self, payload: Dict):
        return {"status": "refunded", "reference": payload.get("transaction_ref")}


# -------------------------
# Bank Processor
# -------------------------
class BankProcessor(BasePaymentProcessor):
    def charge(self, payload: Dict):
        # Placeholder for bank API integration
        return {"status": "pending", "reference": payload.get("transaction_ref")}

    def refund(self, payload: Dict):
        return {"status": "refunded", "reference": payload.get("transaction_ref")}


# -------------------------
# Mobile Money Processor
# -------------------------
class MobileMoneyProcessor(BasePaymentProcessor):
    def charge(self, payload: Dict):
        # Typically pending; confirm via webhook
        return {"status": "pending", "reference": payload.get("transaction_ref")}

    def refund(self, payload: Dict):
        return {"status": "refunded", "reference": payload.get("transaction_ref")}


# -------------------------
# Processor Factory
# -------------------------
def get_payment_processor(method: str) -> BasePaymentProcessor:
    """
    Return an instance of the processor for the given payment method.
    """
    method_map = {
        "cash": CashProcessor,
        "bank": BankProcessor,
        "mobile_money": MobileMoneyProcessor
    }

    processor_cls = method_map.get(method.lower())
    if not processor_cls:
        raise ValueError(f"Unsupported payment method: {method}")

    return processor_cls()
