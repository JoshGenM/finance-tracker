"""
cost_calculator.py
Pure Python calculation logic — no Flask dependency.
Import this in tests, scripts, or other modules.
"""

LITRES_PER_GALLON = 4.54609


def fuel_cost_annual(mileage: float, mpg: float, price_per_litre: float) -> float:
    """Annual fuel spend based on mileage, MPG and pence/litre price."""
    litres_per_mile = (1 / mpg) * LITRES_PER_GALLON
    return mileage * litres_per_mile * price_per_litre


def cost_per_mile(annual_cost: float, mileage: float, as_pence: bool = True) -> float:
    """Convert an annual cost to a per-mile figure (pence by default)."""
    cpm = annual_cost / mileage
    return cpm * 100 if as_pence else cpm


def calculate_all(params: dict, costs: list) -> dict:
    """
    Master calculation.

    params keys:
        mileage         – annual miles driven
        mpg             – miles per gallon
        fuel_price      – £ per litre
        amortise_years  – years to spread capital costs over

    costs items:
        amount      – annual £ cost (or total for capital items)
        is_capital  – bool; capital costs are divided by amortise_years

    Returns a dict with all headline figures.
    """
    mileage = float(params["mileage"])
    mpg = float(params["mpg"])
    fuel_price = float(params["fuel_price"])
    years = float(params["amortise_years"])

    fuel_annual = fuel_cost_annual(mileage, mpg, fuel_price)

    capital_annual = sum(
        c["amount"] / years for c in costs if c.get("is_capital")
    )
    other_annual = sum(
        c["amount"] for c in costs if not c.get("is_capital")
    )

    total_annual = capital_annual + other_annual + fuel_annual
    total_no_depr = other_annual + fuel_annual

    return {
        # headline per-mile figures (pence)
        "fuel_cpm":       round(cost_per_mile(fuel_annual, mileage), 2),
        "running_cpm":    round(cost_per_mile(total_no_depr, mileage), 2),
        "all_in_cpm":     round(cost_per_mile(total_annual, mileage), 2),

        # annual breakdowns (£)
        "fuel_annual":    round(fuel_annual, 2),
        "capital_annual": round(capital_annual, 2),
        "other_annual":   round(other_annual, 2),
        "total_annual":   round(total_annual, 2),

        # monthly equivalent
        "total_monthly":  round(total_annual / 12, 2),
    }
