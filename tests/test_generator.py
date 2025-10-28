import pytest
from shift.generator import generate_rooms, generate_room_code, generate_path_code, generate_code

csv_file = 'tests/test_generator.csv'

def test_generate_rooms():
    rooms, room_lookup = generate_rooms(csv_file)
    assert len(rooms) > 0
    for key, room in rooms.items():
        assert hasattr(room, 'name')
        assert hasattr(room, 'description')
        assert hasattr(room, 'location')

def test_generate_room_code():
    rooms, _ = generate_rooms(csv_file)
    room_code = generate_room_code(rooms)
    assert room_code == '''location_room1 = Room(name="Room1", description="A test room", location="location")
location_room2 = Room(name="Room2", description="Another test room", location="location")
location_room3 = Room(name="Room3", description="Another test room", location="location")
universe.add_rooms([location_room1, location_room2, location_room3])
'''

def test_generate_path_code():
    rooms, room_lookup = generate_rooms(csv_file)
    path_code = generate_path_code(csv_file, rooms, room_lookup)
    assert path_code.startswith('location_door1 = Path')
    assert path_code.endswith('location_door3])\n')

def test_generate_code():
    output = generate_code(csv_file)
    
    assert 'universe.add_rooms([location_room1,' in output
    assert 'universe.add_paths([location_door1,' in output