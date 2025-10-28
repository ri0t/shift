import pytest

from shift.room import Room, Path
from shift.things import Thing

def test_room_init():
    """Test that the Room object is created correctly."""
    room = Room("Room Test", "This is a test room.", "Testlocation")
    assert room.name == "Room Test"
    assert room.description == "This is a test room."

def test_room_add_thing():
    """Test adding an item to the room."""
    room = Room("Room Test", "This is a test room.", "Testlocation")
    thing = Thing("Thing Test", "This is a test thing.")
    room.add_thing(thing)
    assert thing in room.objects

def test_room_remove_item():
    """Test removing an item from the room."""
    room = Room("Room Test", "This is a test room.", "Testlocation")
    thing = Thing("Thing Test", "This is a test thing.")
    room.add_thing(thing)
    room.remove_item(thing)
    assert thing not in room.objects

def test_path_init():
    """Test that the Path object is created correctly."""
    path = Path(
        "Path Test", "This is a test path.", 
        Room("Room Test", "This is a test room.", "Testlocation"), 
        Room("Room Test 2", "This is a test room.", "Testlocation")
    )
    assert path.name == "Path Test"
    assert path.description == "This is a test path."

