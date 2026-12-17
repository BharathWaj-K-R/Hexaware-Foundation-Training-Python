from datetime import date
from decimal import Decimal, InvalidOperation

from exception import (
    InputValidationException,
    InvalidLifecycleTransitionException,
    OverlappingCropCycleException,
    ProduceLotQuantityException,
    RestrictedPesticideWindowException,
    SaleBelowReservePriceException,
)

ALLOWED_TRANSITIONS = {
    "Planned": {"Sown"},
    "Sown": {"Harvested"},
    "Harvested": {"Sold"},
    "Sold": set(),
}


def ToDecimal(value, field_name="value", allow_zero=True):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise InputValidationException(
            f"{field_name} must be a valid number."
        ) from exc

    if not result.is_finite() or result < 0 or (
        not allow_zero and result == 0
    ):
        qualifier = (
            "greater than zero" if not allow_zero else "zero or greater"
        )
        raise InputValidationException(f"{field_name} must be {qualifier}.")
    return result


def ValidateRequiredText(value, field_name):
    if value is None or not str(value).strip():
        raise InputValidationException(f"{field_name} cannot be empty.")
    return str(value).strip()


def ValidateDateRange(start_date, end_date):
    if not isinstance(start_date, date) or not isinstance(end_date, date):
        raise InputValidationException("Dates must be valid date objects.")
    if start_date > end_date:
        raise InputValidationException(
            "Start date cannot be after expected harvest date."
        )


def EnsureNoOverlap(existing_ranges, new_start, new_end):
    ValidateDateRange(new_start, new_end)
    for existing_start, existing_end in existing_ranges:
        if new_start <= existing_end and new_end >= existing_start:
            raise OverlappingCropCycleException(
                "A plot already has a crop cycle overlapping this date range."
            )


def EnsureRestrictedPesticideSafe(
    is_restricted,
    input_type,
    usage_date,
    expected_harvest_date,
):
    if (
        not is_restricted
        or str(input_type).strip().casefold() != "pesticide"
    ):
        return

    days_before_harvest = (expected_harvest_date - usage_date).days
    if 0 <= days_before_harvest <= 14:
        message = (
            "Restricted pesticide use is prohibited within 14 days before "
            f"harvest ({days_before_harvest} days remain)."
        )
        raise RestrictedPesticideWindowException(message)


def EnsureLotQuantity(
    harvested_quantity,
    already_lotted_quantity,
    new_quantity,
):
    harvested = ToDecimal(harvested_quantity, "harvested quantity")
    already = ToDecimal(already_lotted_quantity, "already listed quantity")
    new = ToDecimal(new_quantity, "lot quantity", allow_zero=False)
    if already + new > harvested:
        raise ProduceLotQuantityException(
            "Total produce lots "
            f"({already + new}) cannot exceed harvested "
            f"quantity ({harvested})."
        )


def EnsureSalePrice(sale_price, reserve_price):
    sale = ToDecimal(sale_price, "sale price", allow_zero=False)
    reserve = ToDecimal(reserve_price, "reserve price")
    if sale < reserve:
        raise SaleBelowReservePriceException(
            f"Sale price {sale} cannot be lower than reserve price {reserve}."
        )


def ValidateTransition(current_status, next_status):
    allowed = ALLOWED_TRANSITIONS.get(current_status, set())
    if next_status not in allowed:
        raise InvalidLifecycleTransitionException(
            "Invalid crop-cycle transition: "
            f"{current_status} -> {next_status}."
        )


def CalculateFinancials(revenue, input_cost, commission):
    revenue = ToDecimal(revenue, "revenue")
    input_cost = ToDecimal(input_cost, "input cost")
    commission = ToDecimal(commission, "commission")
    return {
        "revenue": revenue,
        "input_cost": input_cost,
        "commission": commission,
        "profit": revenue - input_cost - commission,
    }


def CalculateYieldPerAcre(harvested_quantity, area_acres):
    quantity = ToDecimal(harvested_quantity, "harvested quantity")
    area = ToDecimal(area_acres, "area", allow_zero=False)
    return quantity / area
