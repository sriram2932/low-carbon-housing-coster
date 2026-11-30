import pytest

from coster.calc import price_all, price_design, recommend, tradeoff
from coster.data import get_design


def test_conventional_totals(designs_and_area, materials):
    floor_area, designs = designs_and_area
    t = price_design(get_design(designs, "conventional"), materials, floor_area)
    assert t.total_cost_sgd == 31620.0
    assert t.total_carbon_kgco2e == 32480.0
    assert t.cost_per_sqm == pytest.approx(351.33, abs=0.01)
    assert t.carbon_per_sqm == pytest.approx(360.89, abs=0.01)


def test_hybrid_totals(designs_and_area, materials):
    floor_area, designs = designs_and_area
    t = price_design(get_design(designs, "low-carbon-hybrid"), materials, floor_area)
    assert t.total_cost_sgd == 32474.0
    assert t.total_carbon_kgco2e == 18860.0


def test_timber_totals(designs_and_area, materials):
    floor_area, designs = designs_and_area
    t = price_design(get_design(designs, "timber-bamboo"), materials, floor_area)
    assert t.total_cost_sgd == 38930.0
    assert t.total_carbon_kgco2e == 14120.0
    assert t.carbon_per_sqm == pytest.approx(156.89, abs=0.01)


def test_hybrid_saves_carbon_for_little_extra_cost(designs_and_area, materials):
    floor_area, designs = designs_and_area
    totals = {t.design_id: t for t in price_all(designs, materials, floor_area)}
    hybrid = totals["low-carbon-hybrid"]
    conv = totals["conventional"]
    assert hybrid.total_carbon_kgco2e < conv.total_carbon_kgco2e * 0.6
    assert hybrid.total_cost_sgd < conv.total_cost_sgd * 1.05


def test_tradeoff_hybrid(designs_and_area, materials):
    floor_area, designs = designs_and_area
    totals = {t.design_id: t for t in price_all(designs, materials, floor_area)}
    tr = tradeoff(totals["conventional"], totals["low-carbon-hybrid"])
    assert tr["cost_change_sgd"] == 854.0
    assert tr["carbon_saved_kgco2e"] == 13620.0
    assert tr["extra_cost_per_kg_saved_sgd"] == pytest.approx(0.0627, abs=0.0001)


def test_tradeoff_timber(designs_and_area, materials):
    floor_area, designs = designs_and_area
    totals = {t.design_id: t for t in price_all(designs, materials, floor_area)}
    tr = tradeoff(totals["conventional"], totals["timber-bamboo"])
    assert tr["cost_change_sgd"] == 7310.0
    assert tr["carbon_saved_kgco2e"] == 18360.0
    assert tr["extra_cost_per_kg_saved_sgd"] == pytest.approx(0.3981, abs=0.0001)


def test_tradeoff_no_saving_gives_none(designs_and_area, materials):
    floor_area, designs = designs_and_area
    totals = {t.design_id: t for t in price_all(designs, materials, floor_area)}
    tr = tradeoff(totals["low-carbon-hybrid"], totals["conventional"])
    assert tr["carbon_saved_kgco2e"] < 0
    assert tr["extra_cost_per_kg_saved_sgd"] is None


def test_recommend_hybrid_at_33000(designs_and_area, materials):
    floor_area, designs = designs_and_area
    best, fits = recommend(designs, materials, floor_area, 33000)
    assert best.design_id == "low-carbon-hybrid"
    assert {t.design_id for t in fits} == {"conventional", "low-carbon-hybrid"}


def test_recommend_conventional_at_32000(designs_and_area, materials):
    floor_area, designs = designs_and_area
    best, _ = recommend(designs, materials, floor_area, 32000)
    assert best.design_id == "conventional"


def test_recommend_timber_at_40000(designs_and_area, materials):
    floor_area, designs = designs_and_area
    best, _ = recommend(designs, materials, floor_area, 40000)
    assert best.design_id == "timber-bamboo"


def test_recommend_none_fits(designs_and_area, materials):
    floor_area, designs = designs_and_area
    best, fits = recommend(designs, materials, floor_area, 10000)
    assert best is None
    assert fits == []


def test_recommend_negative_budget_raises(designs_and_area, materials):
    floor_area, designs = designs_and_area
    with pytest.raises(ValueError):
        recommend(designs, materials, floor_area, -100)
