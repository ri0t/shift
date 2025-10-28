import logging

from typing import Self
from enum import Enum

from shift.base import BaseObject, output

logger = logging.getLogger(__name__)


class Size(Enum):
    """The size of a thing."""

    SMALL = 1
    MEDIUM = 2
    LARGE = 3


class Thing(BaseObject):
    def __init__(
        self,
        name: str,
        description: str,
        amount: int = 1,
        weight: float = 1,
        size: Size = Size.SMALL,
        applicable: bool = False,
        targets: list[str] = [],
        color: str = "blue",
        article: str = "a",
        prep: str = "",
    ) -> None:
        """Create a new Thing object."""

        super().__init__(name, description)
        self.amount = amount
        self.weight: float = weight
        self.size: Size = size
        self.applicable: bool = applicable
        self.targets: List[Thing] = targets
        self.color: str = color
        self.article: str = article
        self.prep: str = prep
        
    def __str__(self) -> None:
        """Return a string representation of the Thing object."""

        return f"{self.name} ({self.size.name}, {self.weight} kg)"

    def reset(self) -> None:
        """Reset the Thing to its initial state."""

        logger.debug("Resetting thing: " + str(self))

    def examine(self, room: "Room" = None, player: "Player" = None) -> None:
        """Examine a specific item in the current room."""

        output(f"You see {self.article} {self.name}.")
        output(f"It weighs {self.weight} kg and is {self.size.name}.")
        output(f"Description: {self.description}\n")

    def take(self, room: "Room", player: "Player") -> None:
        """Take an item from the current room.

        Args
            room (Room): The current room.
            player (Player): The player object.
        """

        if self.weight == 0 or self.size == Size.LARGE:
            output("You can't take that.")
        elif (
            player.left_capacity() > self.weight
        ):  # TODO: Better check capacity in the Player class and just deny it there
            logger.debug(f"Taking {self.article} {self.name}")
            room.remove_item(self)
            player.take_item(self)

    def use(self, target_item: Self = None) -> None:
        """Use an item on another item or object.

        Args
           target_item (Thing): The item or object to apply the action to.
        """

        if self.applicable:
            if target_item is None:
                output("You try to use it, but it doesn't work. Maybe this needs to be applied to something?")
            else:
                output(f"You use it on {target_item.name}.")
        else:
            output("You're using it.")
