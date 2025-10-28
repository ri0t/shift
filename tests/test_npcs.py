import pytest
from adventure.npcs import NPC

def test_npc_init():
    npc = NPC("Test NPC", "This is a test NPC")
    assert npc.name == "Test NPC"
    assert npc.description == "This is a test NPC"

#def test_npc_load_dialogs():
#    npc = NPC("Test NPC", "This is a test NPC")
#    # Mock the file reading
#    with open(f"npcs/{npc.slugify()}.dialog", 'w') as f:
#        f.write("test dialog\n")
#    npc.load_dialogs()
#    assert npc.dialog == prepare_dialog("test dialog")

#def test_npc_talk():
#    # This test is incomplete, but it's a start
#    player = Player()  # Initialize the player object
#    npc = NPC("Test NPC", "This is a test NPC")
#    npc.talk(player)