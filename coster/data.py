"""Load the sample materials library and the sample house designs.

All numbers here are sample. Carbon factors are indicative, based on
commonly published ranges, rounded for a demo. They are not certified
product data, and a real project needs supplier-specific EPDs.
"""

import csv
import json
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@dataclass(frozen=True)
class Material:
    id: str
    name: str
    group: str
    unit: str
    cost_sgd_per_unit: float
    carbon_kgco2e_per_unit: float
    note: str


@dataclass(frozen=True)
class DesignItem:
    material_id: str
    quantity: float


@dataclass(frozen=True)
class Design:
    id: str
    name: str
    description: str
    items: tuple


def load_materials(path=None):
    """Load materials.csv. Returns a dict keyed by material id."""
    path = Path(path) if path else DATA_DIR / "materials.csv"
    materials = {}
    with open(path, newline="", encoding="utf-8") as f:
        lines = [line for line in f if not line.lstrip().startswith("#")]
        rows = [r for r in csv.DictReader(lines) if r.get("id")]
    for row in rows:
        mat = Material(
            id=row["id"].strip(),
            name=row["name"].strip(),
            group=row["group"].strip(),
            unit=row["unit"].strip(),
            cost_sgd_per_unit=float(row["cost_sgd_per_unit"]),
            carbon_kgco2e_per_unit=float(row["carbon_kgco2e_per_unit"]),
            note=row["note"].strip(),
        )
        if mat.cost_sgd_per_unit < 0 or mat.carbon_kgco2e_per_unit < 0:
            raise ValueError(f"Material {mat.id} has a negative cost or carbon factor.")
        materials[mat.id] = mat
    if not materials:
        raise ValueError("No materials found.")
    return materials


def load_designs(path=None, materials=None):
    """Load designs.json. Returns (floor_area_sqm, list of Design)."""
    path = Path(path) if path else DATA_DIR / "designs.json"
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    floor_area = float(raw["house"]["floor_area_sqm"])
    if floor_area <= 0:
        raise ValueError("Floor area must be positive.")
    if materials is None:
        materials = load_materials()
    designs = []
    for d in raw["designs"]:
        items = tuple(
            DesignItem(material_id=i["material_id"], quantity=float(i["quantity"]))
            for i in d["items"]
        )
        for item in items:
            if item.material_id not in materials:
                raise ValueError(f"Design {d['id']} uses unknown material {item.material_id}.")
            if item.quantity <= 0:
                raise ValueError(f"Design {d['id']} has a bad quantity for {item.material_id}.")
        designs.append(Design(id=d["id"], name=d["name"], description=d["description"], items=items))
    if not designs:
        raise ValueError("No designs found.")
    return floor_area, designs


def get_design(designs, design_id):
    for d in designs:
        if d.id == design_id:
            return d
    raise ValueError(f"Unknown design: {design_id}.")
