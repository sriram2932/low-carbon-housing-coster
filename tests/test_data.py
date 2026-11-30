import pytest

from coster.data import get_design, load_designs, load_materials


def test_materials_count_and_groups(materials):
    assert len(materials) == 18
    groups = {m.group for m in materials.values()}
    assert {"concrete", "steel", "wall", "plaster", "floor", "roof"}.issubset(groups)


def test_low_carbon_materials_present(materials):
    for mid in ["concrete-flyash", "concrete-recycled", "bamboo-structural",
                "timber-structural", "plaster-lime", "steel-recycled", "block-earth"]:
        assert mid in materials


def test_flyash_beats_opc_on_carbon(materials):
    assert materials["concrete-flyash"].carbon_kgco2e_per_unit < materials["concrete-opc"].carbon_kgco2e_per_unit
    assert materials["block-earth"].carbon_kgco2e_per_unit < materials["brick-clay"].carbon_kgco2e_per_unit
    assert materials["plaster-lime"].carbon_kgco2e_per_unit < materials["plaster-cement"].carbon_kgco2e_per_unit


def test_all_materials_positive(materials):
    for m in materials.values():
        assert m.cost_sgd_per_unit > 0
        assert m.carbon_kgco2e_per_unit > 0
        assert m.unit in {"m3", "kg", "m2"}


def test_designs_loaded(designs_and_area):
    floor_area, designs = designs_and_area
    assert floor_area == 90
    assert [d.id for d in designs] == ["conventional", "low-carbon-hybrid", "timber-bamboo"]


def test_get_design_unknown(designs_and_area):
    _, designs = designs_and_area
    with pytest.raises(ValueError):
        get_design(designs, "no-such-design")


def test_design_uses_known_materials_only(designs_and_area, materials):
    _, designs = designs_and_area
    for d in designs:
        for item in d.items:
            assert item.material_id in materials
            assert item.quantity > 0
