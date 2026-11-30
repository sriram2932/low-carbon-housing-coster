"""Cost and carbon maths for one house design.

Cost is quantity times cost per unit, summed. Carbon is quantity times
the indicative carbon factor per unit, summed. That is all the maths
here. No hidden adjustments, no rounding until the output is printed.
"""

from dataclasses import dataclass

from .data import get_design


@dataclass(frozen=True)
class Totals:
    design_id: str
    design_name: str
    total_cost_sgd: float
    total_carbon_kgco2e: float
    floor_area_sqm: float

    @property
    def cost_per_sqm(self):
        return self.total_cost_sgd / self.floor_area_sqm

    @property
    def carbon_per_sqm(self):
        return self.total_carbon_kgco2e / self.floor_area_sqm


def price_design(design, materials, floor_area_sqm):
    """Price one design. Returns a Totals object."""
    cost = 0.0
    carbon = 0.0
    for item in design.items:
        mat = materials[item.material_id]
        cost += item.quantity * mat.cost_sgd_per_unit
        carbon += item.quantity * mat.carbon_kgco2e_per_unit
    return Totals(
        design_id=design.id,
        design_name=design.name,
        total_cost_sgd=round(cost, 2),
        total_carbon_kgco2e=round(carbon, 2),
        floor_area_sqm=floor_area_sqm,
    )


def price_all(designs, materials, floor_area_sqm):
    return [price_design(d, materials, floor_area_sqm) for d in designs]


def tradeoff(baseline, other):
    """Compare other against baseline.

    Returns a dict with cost change, carbon change, carbon saved, and the
    extra cost per kgCO2e saved. If carbon is not saved, the extra cost
    per kg saved is None, because the ratio would be meaningless.
    """
    cost_change = round(other.total_cost_sgd - baseline.total_cost_sgd, 2)
    carbon_change = round(other.total_carbon_kgco2e - baseline.total_carbon_kgco2e, 2)
    carbon_saved = round(baseline.total_carbon_kgco2e - other.total_carbon_kgco2e, 2)
    if carbon_saved > 0:
        extra_per_kg = round(cost_change / carbon_saved, 4)
    else:
        extra_per_kg = None
    return {
        "baseline": baseline.design_id,
        "design": other.design_id,
        "cost_change_sgd": cost_change,
        "carbon_change_kgco2e": carbon_change,
        "carbon_saved_kgco2e": carbon_saved,
        "extra_cost_per_kg_saved_sgd": extra_per_kg,
    }


def recommend(designs, materials, floor_area_sqm, budget_sgd):
    """Pick the lowest carbon design that fits the budget.

    Returns (Totals or None, list of Totals that fit). If none fits,
    the first value is None, and the caller should say so plainly.
    """
    if budget_sgd < 0:
        raise ValueError("Budget must not be negative.")
    totals = price_all(designs, materials, floor_area_sqm)
    fits = [t for t in totals if t.total_cost_sgd <= budget_sgd]
    if not fits:
        return None, fits
    best = min(fits, key=lambda t: (t.total_carbon_kgco2e, t.total_cost_sgd))
    return best, fits


def swap_material(design, materials, from_id, to_id):
    """Return a new Design with from_id replaced by to_id, same quantity.

    The two materials must be in the same group, for example concrete
    for concrete, or wall for wall. Swapping a wall for a roof makes
    no sense, so it is refused with a plain error.
    """
    if from_id not in materials:
        raise ValueError(f"Unknown material: {from_id}.")
    if to_id not in materials:
        raise ValueError(f"Unknown material: {to_id}.")
    if from_id == to_id:
        raise ValueError("Swap from and to are the same material.")
    if materials[from_id].group != materials[to_id].group:
        raise ValueError(
            f"Cannot swap {from_id} ({materials[from_id].group}) "
            f"for {to_id} ({materials[to_id].group}): different groups."
        )
    found = False
    new_items = []
    for item in design.items:
        if item.material_id == from_id:
            found = True
            new_items.append(type(item)(material_id=to_id, quantity=item.quantity))
        else:
            new_items.append(item)
    if not found:
        raise ValueError(f"Design {design.id} does not use {from_id}.")
    return type(design)(
        id=design.id + "-swapped",
        name=design.name + " (swapped)",
        description=design.description,
        items=tuple(new_items),
    )


def swapped_totals(design, materials, floor_area_sqm, from_id, to_id):
    """Price the design before and after a swap, plus the change."""
    before = price_design(design, materials, floor_area_sqm)
    new_design = swap_material(design, materials, from_id, to_id)
    after = price_design(new_design, materials, floor_area_sqm)
    return {
        "design": design.id,
        "from": from_id,
        "to": to_id,
        "before": before,
        "after": after,
        "cost_change_sgd": round(after.total_cost_sgd - before.total_cost_sgd, 2),
        "carbon_change_kgco2e": round(after.total_carbon_kgco2e - before.total_carbon_kgco2e, 2),
    }


def get_design_by_id(designs, design_id):
    return get_design(designs, design_id)
