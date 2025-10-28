import pytest
from shift.player import Player
from shift.things import Thing
from shift import quests

def test_quest_condition_player_entered_room():
    quest = quests.QuestConditionPlayerEnteredRoom("Test Quest", "This is a test quest.", "room123")
    player = Player("test_player", "test_player_description")
    player.set_room("room123")

    assert quest.check(player)

def test_quest_condition_player_has_thing():
    player = Player("test_player", "test_player_description")
    item = Thing("item123", "This is an item.")
    player.take_item(item)
    quest = quests.QuestConditionPlayerHasThing("Test Quest", "This is a test quest.", item)
    assert quest.check(player)