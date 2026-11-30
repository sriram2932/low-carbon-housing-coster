import pytest

from coster.calc import swapped_totals
from coster.data import get_design


def test_swap_opc_to_flyash(designs_and_area, materials):
    floor_area, designs = designs_and_area
    design = get_design(designs, "conventional")
    result = swapped_totals(design, materials, floor_area, "concrete-opc", "concrete-flyash")
    assert result["cost_change_sgd"] == -266.0
    assert result["carbon_change_kgco2e"] == -3800.0
    assert result["after"].total_cost_sgd == 31354.0
    assert result["after"].total_carbon_kgco2e == 28680.0


def test_swap_steel_to_recycled(designs_and_area, materials):
    floor_area, designs = designs_and_area
    design = get_design(designs, "conventional")
    result = swapped_totals(design, materials, floor_area, "steel-rebar", "steel-recycled")
    assert result["cost_change_sgd"] == 420.0
    assert result["carbon_change_kgco2e"] == -1960.0


def test_swap_brick_to_earth_block(designs_and_area, materials):
    floor_area, designs = designs_and_area
    design = get_design(designs, "conventional")
    result = swapped_totals(design, materials, floor_area, "brick-clay", "block-earth")
    assert result["cost_change_sgd"] == -4440.0
    assert result["carbon_change_kgco2e"] == -5640.0


def test_swap_does_not_change_original(designs_and_area, materials):
    floor_area, designs = designs_and_area
    design = get_design(designs, "conventional")
    swapped_totals(design, materials, floor_area, "concrete-opc", "concrete-flyash")
    assert design.items[0].material_id == "concrete-opc"


def test_swap_different_groups_refused(designs_and_area, materials):
    floor_area, designs = designs_and_area
    design = get_design(designs, "conventional")
    with pytest.raises(ValueError):
        swapped_totals(design, materials, floor_area, "brick-clay", "roof-metal")


def test_swap_material_not_in_design(designs_and_area, materials):
    floor_area, designs = designs_and_area
    design = get_design(designs, "timber-bamboo")
    with pytest.raises(ValueError):
        swapped_totals(design, materials, floor_area, "concrete-opc", "concrete-flyash")


def test_swap_unknown_material(designs_and_area, materials):
    floor_area, designs = designs_and_area
    design = get_design(designs, "conventional")
    with pytest.raises(ValueError):
        swapped_totals(design, materials, floor_area, "concrete-opc", "no-such-material")


def test_swap_same_material_refused(designs_and_area, materials):
    floor_area, designs = designs_and_area
    design = get_design(designs, "conventional")
    with pytest.raises(ValueError):
        swapped_totals(design, materials, floor_area, "concrete-opc", "concrete-opc")
