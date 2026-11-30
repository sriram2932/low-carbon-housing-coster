"""Command line interface for the low carbon housing coster."""

import argparse
import json
import sys

from .calc import price_all, price_design, recommend, swapped_totals, tradeoff
from .data import get_design, load_designs, load_materials


def _load():
    materials = load_materials()
    floor_area, designs = load_designs(materials=materials)
    return materials, floor_area, designs


def _money(value):
    return f"SGD {value:,.2f}"


def _table(rows):
    widths = [max(len(str(r[i])) for r in rows) for i in range(len(rows[0]))]
    lines = []
    for i, row in enumerate(rows):
        line = " | ".join(str(c).ljust(widths[j]) for j, c in enumerate(row))
        lines.append(line)
        if i == 0:
            lines.append("-+-".join("-" * w for w in widths))
    return "\n".join(lines)


def cmd_list_materials(args):
    materials, _, _ = _load()
    rows = [["ID", "Material", "Group", "Unit", "Cost SGD", "Carbon kgCO2e"]]
    for m in sorted(materials.values(), key=lambda x: (x.group, x.name)):
        rows.append([m.id, m.name, m.group, m.unit, f"{m.cost_sgd_per_unit:,.2f}", f"{m.carbon_kgco2e_per_unit:,.2f}"])
    print(_table(rows))
    print("\nCarbon factors are INDICATIVE, based on commonly published ranges.")
    print("They are not certified product data. A real project needs supplier EPDs.")
    return 0


def cmd_compare(args):
    materials, floor_area, designs = _load()
    totals = price_all(designs, materials, floor_area)
    if args.json:
        print(json.dumps([t.__dict__ for t in totals], indent=2))
        return 0
    rows = [["Design", "Cost SGD", "Carbon kgCO2e", "Cost per sqm", "Carbon per sqm"]]
    for t in totals:
        rows.append([
            t.design_name,
            f"{t.total_cost_sgd:,.2f}",
            f"{t.total_carbon_kgco2e:,.2f}",
            f"{t.cost_per_sqm:,.2f}",
            f"{t.carbon_per_sqm:,.2f}",
        ])
    print(f"Small single-storey house, {floor_area:.0f} sqm")
    print(_table(rows))
    print()
    baseline = totals[0]
    print(f"Tradeoff vs {baseline.design_name} (the conventional design):")
    for other in totals[1:]:
        tr = tradeoff(baseline, other)
        per_kg = tr["extra_cost_per_kg_saved_sgd"]
        per_kg_text = f"SGD {per_kg:.4f} per kgCO2e saved" if per_kg is not None else "no carbon saved"
        print(
            f"- {other.design_name}: cost {tr['cost_change_sgd']:+,.2f} SGD, "
            f"carbon {tr['carbon_change_kgco2e']:+,.2f} kgCO2e, "
            f"saved {tr['carbon_saved_kgco2e']:,.2f} kgCO2e, {per_kg_text}"
        )
    return 0


def cmd_show(args):
    materials, floor_area, designs = _load()
    design = get_design(designs, args.design)
    total = price_design(design, materials, floor_area)
    print(f"{design.name} ({design.id})")
    print(design.description)
    print()
    rows = [["Material", "Qty", "Unit", "Cost SGD", "Carbon kgCO2e"]]
    for item in design.items:
        mat = materials[item.material_id]
        rows.append([
            mat.name,
            f"{item.quantity:g}",
            mat.unit,
            f"{item.quantity * mat.cost_sgd_per_unit:,.2f}",
            f"{item.quantity * mat.carbon_kgco2e_per_unit:,.2f}",
        ])
    print(_table(rows))
    print()
    print(f"Total cost: {_money(total.total_cost_sgd)} ({_money(total.cost_per_sqm)} per sqm)")
    print(f"Total carbon: {total.total_carbon_kgco2e:,.2f} kgCO2e ({total.carbon_per_sqm:,.2f} per sqm)")
    return 0


def cmd_recommend(args):
    materials, floor_area, designs = _load()
    best, fits = recommend(designs, materials, floor_area, args.budget)
    if best is None:
        print(f"No design fits a budget of {_money(args.budget)}.")
        print("Cheapest design is:")
        cheapest = min(price_all(designs, materials, floor_area), key=lambda t: t.total_cost_sgd)
        print(f"- {cheapest.design_name}: {_money(cheapest.total_cost_sgd)}")
        return 0
    print(f"Budget: {_money(args.budget)}")
    print(f"Recommended: {best.design_name} ({best.design_id})")
    print(f"Cost: {_money(best.total_cost_sgd)}, carbon: {best.total_carbon_kgco2e:,.2f} kgCO2e")
    print(f"That is the lowest carbon design that fits the budget.")
    if len(fits) > 1:
        print("Other designs that fit:")
        for t in sorted(fits, key=lambda x: x.total_carbon_kgco2e):
            if t.design_id != best.design_id:
                print(f"- {t.design_name}: {_money(t.total_cost_sgd)}, {t.total_carbon_kgco2e:,.2f} kgCO2e")
    return 0


def cmd_swap(args):
    materials, floor_area, designs = _load()
    design = get_design(designs, args.design)
    try:
        result = swapped_totals(design, materials, floor_area, args.from_id, args.to_id)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    before = result["before"]
    after = result["after"]
    print(f"Design: {design.name}")
    print(f"Swap: {args.from_id} -> {args.to_id}")
    print(f"Cost: {_money(before.total_cost_sgd)} -> {_money(after.total_cost_sgd)} "
          f"({result['cost_change_sgd']:+,.2f} SGD)")
    print(f"Carbon: {before.total_carbon_kgco2e:,.2f} -> {after.total_carbon_kgco2e:,.2f} kgCO2e "
          f"({result['carbon_change_kgco2e']:+,.2f} kgCO2e)")
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="coster", description="Price a small house in SGD and in kgCO2e.")
    sub = p.add_subparsers(dest="command", required=True)
    sp = sub.add_parser("list-materials", help="List the sample materials library.")
    sp.set_defaults(func=cmd_list_materials)
    sp = sub.add_parser("compare", help="Compare all designs side by side.")
    sp.add_argument("--json", action="store_true", help="Print totals as JSON.")
    sp.set_defaults(func=cmd_compare)
    sp = sub.add_parser("show", help="Show one design in detail.")
    sp.add_argument("--design", required=True, help="Design id, e.g. conventional.")
    sp.set_defaults(func=cmd_show)
    sp = sub.add_parser("recommend", help="Lowest carbon design that fits a budget.")
    sp.add_argument("--budget", type=float, required=True, help="Budget in SGD.")
    sp.set_defaults(func=cmd_recommend)
    sp = sub.add_parser("swap", help="Swap one material for another in a design.")
    sp.add_argument("--design", required=True, help="Design id, e.g. conventional.")
    sp.add_argument("--from", dest="from_id", required=True, help="Material id to replace.")
    sp.add_argument("--to", dest="to_id", required=True, help="Material id to use instead.")
    sp.set_defaults(func=cmd_swap)
    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
