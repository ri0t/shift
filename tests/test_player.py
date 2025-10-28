import pytest

from shift.player import Player
from shift.things import Thing
from shift.quests import Quest

def test_player_init():
    """Test that a player can be initialized with name and description."""
    player = Player("John", "Player")
    assert isinstance(player, Player)
    assert player.name == "John"
    assert player.description == "Player"

def test_player_left_capacity():
    """Test that the left capacity is calculated correctly."""
    player = Player("John", "Player")
    item1 = Thing(name="item1", description="Item description", weight=10.0)  # example item
    item2 = Thing(name="item2", description="Item description", weight=20.0)  # example item
    player.inventory.append(item1)
    player.inventory.append(item2)
    assert round(player.left_capacity(), 2) == 20.00

def test_player_has_item():
    """Test that the has_item method returns True for items in inventory."""
    player = Player("John", "Player")
    item = Thing(name="item1", description="Item description", weight=10.0)  # example item
    player.inventory.append(item)
    assert player.has_item(item)

def test_player_take_item():
    """Test that the take_item method adds an item to the player's inventory."""
    player = Player("John", "Player")
    item = Thing(name="item1", description="Item description", weight=10.0)  # example item
    player.take_item(item)
    assert item in player.inventory

def test_player_remove_item():
    """Test that the remove_item method removes an item from the player's inventory."""
    player = Player("John", "Player")
    item = Thing(name="item1", description="Item description", weight=10.0)  # example item
    player.take_item(item)
    assert item in player.inventory
    player.remove_item(item)
    assert item not in player.inventory

def test_player_present_inventory():
    """Test that the present_inventory method prints the correct inventory."""
    player = Player("John", "Player")
    item1 = Thing(name="item1", description="Item description", weight=10.0)  # example item
    item2 = Thing(name="item2", description="Item description", weight=20.0)  # example item
    player.inventory.append(item1)
    player.inventory.append(item2)

    # TODO: Test output
    player.present_inventory()

def test_player_add_quest():
    """Test that the add_quest method adds a quest to the player."""
    player = Player("John", "Player")
    quest = Quest(name="Quest1", description="Quest description")  # example quest
    player.add_quest(quest)
    assert quest.name in player.quests

def test_player_present_quests():
    """Test that the present_quests method prints the correct quests."""
    player = Player("John", "Player")
    quest = Quest(name="Quest1", description="Quest description")  # example quest
    player.add_quest(quest)
    
    # TODO: Test output
    player.present_quests()

def test_player_check_quest_conditions():
    """Test that the check_quest_conditions method returns True for completed quests."""
    pass  # TODO: Implement this test case
