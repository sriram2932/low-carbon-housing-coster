import pytest

from coster.data import load_designs, load_materials


@pytest.fixture()
def materials():
    return load_materials()


@pytest.fixture()
def designs_and_area(materials):
    floor_area, designs = load_designs(materials=materials)
    return floor_area, designs
