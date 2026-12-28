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
        "race": Race.astra,
        "sex": Sex.male,
        "subtype": Subtype.cadian,
        "rank": Rank.lieutenant,
    }]

@pytest.fixture
def image_teardown():
    images = []
    yield images
    for image in images:
        image.close()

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

def testDebugMode(params, caplog, image_teardown):
    portraits = Portrait(params).getPortraits()
    image_teardown.extend(portraits)
    # Verify that debug output is printed to the console
    caplog.clear()
    with caplog.at_level(logging.DEBUG):
        portrait = Portrait(params)
        image_teardown.extend(portrait.getPortraits())
        assert caplog.record_tuples[0:6] == [("comgen.portrait", logging.INFO, f"Generating portraits for {len(params)} commanders"),
                                        ("comgen.portrait", logging.INFO, f"\tSeed generated: {portrait.seed[-1]}"),
                                        ("comgen.portrait", logging.DEBUG, f"\tCommander #1 Selected database path: {portrait.databasePaths[0]}"),
                                        ("comgen.portrait", logging.DEBUG, f"\tCommander #1 Selected face files: {portrait.faceFiles[0]}"),
                                        ("comgen.portrait", logging.DEBUG, f"\tCommander #1 Selected uniform files: {portrait.uniformFiles[0]}"),
                                        ("comgen.portrait", logging.DEBUG, f"\tCommander #1 Selected face image: {portrait.selectedFaceFiles[0]} at row {portrait.selectedFaceRowCol[0][0]} and column {portrait.selectedFaceRowCol[0][1]}")]
        assert caplog.record_tuples[14:16] == [("comgen.portrait", logging.DEBUG, f"Image database size: 606x491"),
                                               ("comgen.portrait", logging.DEBUG, f"\tCommander #1 Selected uniform image: {portrait.selectedUniformFiles[0]} at row {portrait.selectedUniformRowCol[0][0]} and column {portrait.selectedUniformRowCol[0][1]}")]
        assert caplog.record_tuples[24:26] == [("comgen.portrait", logging.DEBUG, f"Image database size: 1189x725"),
                                                ("comgen.portrait", logging.INFO, f"\tCommander #1 portrait generated.")]

def testInfoModeMultiPortraits(params, caplog, image_teardown):
    params_multiple = params * 3  # Generate 3 portraits
    portraits = Portrait(params_multiple).getPortraits()
    image_teardown.extend(portraits)
    # Verify that info output is printed to the console
    caplog.clear()
    with caplog.at_level(logging.INFO):
        portrait = Portrait(params_multiple)
        image_teardown.extend(portrait.getPortraits())