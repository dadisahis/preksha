"""Canonical categories supplied by the data source for the POC."""
from enum import StrEnum


class SpendingCategory(StrEnum):
    GROCERIES = "groceries"
    FOOD_DELIVERY = "food_delivery"
    DINING_OUT = "dining_out"
    CABS = "cabs"
    METRO = "metro"
    BUS = "bus"
    FUEL = "fuel"
    MEDICINE = "medicine"
    MEDICAL_CONSULTATION = "medical_consultation"
    RENT = "rent"
    UTILITIES = "utilities"
    SHOPPING = "shopping"
    EDUCATION = "education"
    LOAN_INTEREST = "loan_interest"
    DISCRETIONARY = "discretionary"
    BUSINESS_EXPENSES = "business_expenses"
    CUSTOMER_REFUND = "customer_refund"
    FAMILY_SUPPORT = "family_support"
    INSURANCE = "insurance"
    INVENTORY = "inventory"
    PERSONAL_CARE = "personal_care"
    SUBSCRIPTIONS = "subscriptions"
    TRAVEL = "travel"
    VEHICLE_MAINTENANCE = "vehicle_maintenance"


class IncomeCategory(StrEnum):
    SALARY = "salary"
    CLIENT_PAYMENT = "client_payment"
    BUSINESS_INCOME = "business_income"
    OTHER_INCOME = "other_income"


SPENDING_CATEGORY_VALUES = frozenset(item.value for item in SpendingCategory)
INCOME_CATEGORY_VALUES = frozenset(item.value for item in IncomeCategory)
TRANSACTION_CATEGORIES = SPENDING_CATEGORY_VALUES | INCOME_CATEGORY_VALUES


def category_matches_kind(category: str | None, kind: str | None) -> bool:
    if category is None:
        return True
    if kind == "expense":
        return category in SPENDING_CATEGORY_VALUES
    if kind == "income":
        return category in INCOME_CATEGORY_VALUES
    return False


class SpendingGroup(StrEnum):
    FOOD = "food"
    TRANSPORT = "transport"
    HEALTH = "health"
    HOUSEHOLD = "household"
    COMMITMENTS = "commitments"


CATEGORY_GROUPS = {
    SpendingGroup.FOOD: (SpendingCategory.FOOD_DELIVERY, SpendingCategory.DINING_OUT),
    SpendingGroup.TRANSPORT: (
        SpendingCategory.CABS, SpendingCategory.METRO, SpendingCategory.BUS, SpendingCategory.FUEL,
    ),
    SpendingGroup.HEALTH: (SpendingCategory.MEDICINE, SpendingCategory.MEDICAL_CONSULTATION),
    SpendingGroup.HOUSEHOLD: (
        SpendingCategory.RENT, SpendingCategory.UTILITIES,
        SpendingCategory.SHOPPING, SpendingCategory.DISCRETIONARY,
    ),
    SpendingGroup.COMMITMENTS: (SpendingCategory.EDUCATION, SpendingCategory.LOAN_INTEREST),
}


def resolve_categories(category: SpendingCategory | SpendingGroup | None) -> tuple[SpendingCategory, ...] | None:
    if category is None:
        return None
    if isinstance(category, SpendingGroup):
        return CATEGORY_GROUPS[category]
    return (category,)
