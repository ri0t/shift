import pytest
from adventure.base import BaseObject

@pytest.fixture
def base_obj():
    return BaseObject("Test Object", "This is a test object")

def test_init(base_obj):
    assert base_obj.name == "Test Object"
    assert base_obj.description == "This is a test object"

def test_slugify(base_obj):
    assert base_obj.slugify() == "test-object"

def test_set_room(base_obj):
    room = "Room"
    base_obj.set_room(room)
    assert base_obj.room == room

def test_formatting(base_obj):
    assert f"{base_obj}" == "Test Object"