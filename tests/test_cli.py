import json

import pytest

from coster.cli import main


def test_cli_compare(capsys):
    assert main(["compare"]) == 0
    out = capsys.readouterr().out
    assert "Conventional concrete" in out
    assert "Low-carbon hybrid" in out
    assert "31,620.00" in out
    assert "32,480.00" in out
    assert "18,860.00" in out


def test_cli_compare_json(capsys):
    assert main(["compare", "--json"]) == 0
    out = capsys.readouterr().out
    data = json.loads(out)
    assert len(data) == 3
    by_id = {d["design_id"]: d for d in data}
    assert by_id["timber-bamboo"]["total_cost_sgd"] == 38930.0
    assert by_id["timber-bamboo"]["total_carbon_kgco2e"] == 14120.0


def test_cli_list_materials(capsys):
    assert main(["list-materials"]) == 0
    out = capsys.readouterr().out
    assert "concrete-flyash" in out
    assert "bamboo-structural" in out
    assert "INDICATIVE" in out


def test_cli_show(capsys):
    assert main(["show", "--design", "conventional"]) == 0
    out = capsys.readouterr().out
    assert "Total cost: SGD 31,620.00" in out
    assert "Total carbon: 32,480.00 kgCO2e" in out


def test_cli_recommend_33000(capsys):
    assert main(["recommend", "--budget", "33000"]) == 0
    out = capsys.readouterr().out
    assert "Recommended: Low-carbon hybrid" in out
    assert "SGD 32,474.00" in out


def test_cli_recommend_none_fits(capsys):
    assert main(["recommend", "--budget", "10000"]) == 0
    out = capsys.readouterr().out
    assert "No design fits" in out
    assert "Conventional concrete" in out


def test_cli_swap(capsys):
    assert main(["swap", "--design", "conventional", "--from", "concrete-opc", "--to", "concrete-flyash"]) == 0
    out = capsys.readouterr().out
    assert "-266.00 SGD" in out
    assert "-3,800.00 kgCO2e" in out


def test_cli_swap_bad_group_returns_2(capsys):
    assert main(["swap", "--design", "conventional", "--from", "brick-clay", "--to", "roof-metal"]) == 2
    err = capsys.readouterr().err
    assert "different groups" in err


def test_cli_unknown_design_raises():
    with pytest.raises(ValueError):
        main(["show", "--design", "no-such-design"])
