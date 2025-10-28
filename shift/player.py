import logging

from typing import Any

from shift.base import BaseObject, output
from shift.things import Thing
from shift.quests import Quest

logger = logging.getLogger(__name__)

class Player(BaseObject):
    """The player of the game"""

    def __init__(self, name:str, description:str) -> None:
        """Create a new Player object."""

        super().__init__(name, description)
        self.room = None
        self.state:Dict = {}
        self.money:int = 5
        self.history:List[str] = []
        self.inventory:List[Thing] = []  # list of items
        self.carrying_capacity:float ()= 50.0
        self.quests:Dict[Quest] = {}
        self.has_moved:bool = True
        self.seen_rooms:list[Room] = []
        self._item_lookup:Dict[str, Thing] = {}

    def left_capacity(self) -> float:
        """Calculate how much capacity is left in the player's inventory."""

        return self.carrying_capacity - sum([item.weight for item in self.inventory])

    def has_item(self, thing:[Thing, str]) -> bool:
        """Check if the player has a specific item in their inventory.
        
        Args (one MUST be supplied):
            item (Thing, optional): The specific item to check for. Defaults to None.
            item_name (str, optional): The name of the item to check for. Defaults to None.
        """
        logger.debug(f"Checking inventory for {thing}")
        if isinstance(thing, Thing):
            result = thing in self.inventory
        elif isinstance(thing, str):
            result = thing in self._item_lookup.keys()
        if not result:
            logger.debug(f"Thing not found in inventory: {thing}\n{self.inventory}")
        logger.debug(f"Player has_item {thing}: {result}")
        return result
    
    def take_item(self, item:Thing) -> None:
        """Add an item to the player's inventory.
        
        Args:
            item (Thing): The specific item to add to the player's inventory.
        """
        
        self.inventory.append(item)
        self._item_lookup[item.name] = item
        output(f"[green]You take {item.article} {item.name}.[/green]")

    def remove_item(self, item:Thing=None, item_name:str=None) -> None:
        """Remove an item from the player's inventory.
        
        Args (one MUST be supplied):
            item (Thing, optional): The specific item to remove from the player's inventory. Defaults to None.
            item_name (str, optional): The name of the item to remove from the player's inventory. Defaults to None.
        """
        if item is None and item_name is None:
            raise ValueError('You must specify an item or its name.')
        elif item is not None and item_name is not None:
            raise ValueError('You cannot specify both an item and its name.')
        if item is None:
            item = self._item_lookup[item_name]
        self.inventory.remove(item)
        del self._item_lookup[item.name]

    def present_inventory(self) -> None:
        """Present the player's inventory."""

        if len(self.inventory) == 0:
            output("Sorry, but you're not carrying anything.")
        else:
            output(f"You are carrying {len(self.inventory)} items:")
            for item in self.inventory:
                output(f" - [{item.color}]{item}[/{item.color}] ({item.weight}kg {item.size.name})")

    def add_quest(self, quest) -> None:
        """Add a quest to the player.
        
        Args:
            quest (Quest): The quest to add.
        """

        self.quests[quest.name] = quest

    def present_quests(self, show_done=False) -> None:
        """Present the player's quests."""
        
        quest_count = len(self.quests)
        if quest_count == 0:
            output("You have no quests.")
            return

        output(f"You have {len(self.quests)} quests:")
        for i, quest_name in enumerate(self.quests):
            quest = self.quests[quest_name]
            if quest.completed and not show_done:
                continue
            output(f" {i+1}. {quest.name} - {quest.description}")
            quest.present_details()
    
    def check_quest_conditions(self) -> bool:
        """Check all conditions of the quests to see if they are met."""

        logger.debug("Checking quest conditions")
        for quest_name, quest in self.quests.items():
            logger.debug(f"Checking quest {quest}")
            result = quest.check_conditions(self)
            if result:
                pass
                # TODO: Update self.state to reflect completed quest
