import pprint
import logging
import pytest
from PIL import Image

from comgen.portrait import Portrait
from comgen.portrait import IMAGE_HEIGHT, IMAGE_WIDTH
from comgen.enums import Race, Rank, Sex, Subtype

@pytest.fixture
def params():
    return [{
        "race": Race.astra.title,
        "sex": Sex.male.title,
        "subtype": Subtype.cadian.title,
        "rank": Rank.lieutenant.title,
    }]

def testGenerateCadianMalePortrait(params):
    portraits = Portrait(params).getPortraits()
    # Verify getter method returns a list of portraits
    assert isinstance(portraits, list)
    assert len(portraits) == 1
    assert isinstance(portraits[0], Image.Image)
    # Verify that the generated portrait has the expected dimensions
    assert portraits[0].size == (IMAGE_WIDTH, IMAGE_HEIGHT)

def testSeedRandomness(params):
    portraits1 = Portrait(params).getPortraits()
    portraits2 = Portrait(params).getPortraits()
    # Verify that two different instances of Portrait with the same parameters produce different portraits
    assert portraits1[0].tobytes() != portraits2[0].tobytes()

def testSeedReproducibility(params):
    seed = 42
    portraits1 = Portrait(params, seed=seed).getPortraits()
    portraits2 = Portrait(params, seed=seed).getPortraits()
    # Verify that two instances of Portrait with the same parameters and the same seed produce identical portraits
    assert portraits1[0].tobytes() == portraits2[0].tobytes()

def testMultiplePortraits(params):
    params_multiple = params * 3  # Generate 3 portraits
    portraits = Portrait(params_multiple).getPortraits()
    # Verify that the number of generated portraits matches the number of parameter sets
    assert len(portraits) == 3
    for portrait in portraits:
        assert isinstance(portrait, Image.Image)
        assert portrait.size == (IMAGE_WIDTH, IMAGE_HEIGHT)