import logging
import random

from typing import Self
from enum import Enum

from shift.base import BaseObject, output
from shift.things import Thing
from shift.npcs import NPC


logger = logging.getLogger(__name__)


class Room(BaseObject):
    """A single room connected to other rooms or locations"""

    def __init__(self, name: str, description: str, location: str, prep: str = "at", article: str = "the"):
        """Create a new Room object."""

        super().__init__(name, description)
        self.objects: [Thing] = []
        self.seen_objects: [Thing] = []
        self.hidden_objects: [Thing] = []
        self.npcs: [NPC] = []
        self.state: dict = {}
        self.location: str = location
        self.prep: str = prep
        self.article: str = article
        
        self._visited: bool = False
        self._item_lookup: dict[str, Thing] = {}
        self._npc_lookup: dict[str, NPC] = {}
 
    def add_object(self, thing: "Thing", seen: bool = True) -> None:
        self.objects.append(thing)
        self._item_lookup[thing.name] = thing
        if seen:
            self.seen_objects.append(thing)
        else:
            self.hidden_objects.append(thing)

    def __repr__(self) -> str:
        """Return a string representation of the room."""

        return f"{self.name} ({self.location})"

    def slugify(self) -> str:
        """Return a string representation of the object's name."""
        return f"{self.name.lower()}_{self.location.lower()}".replace(" ", "_").replace("(", "_").replace(")", "_").replace("-", "_").replace(":", "_")

    def reset(self) -> None:
        """Reset the room to its initial state."""

        logger.debug("Resetting room: " + str(self))
        
        self._item_lookup = {}
        self._npc_lookup = {}
        for item in self.objects:
            item.reset()
            item.set_room(self)
            self._item_lookup[item.name] = item
        for npc in self.npcs:
            npc.reset()
            npc.set_room(self)
            self._npc_lookup[npc.name] = npc

    def enter(self, origin: Self = None) -> bool:
        """Enter the specified room.
        
        Args
            origin (Room): The room the player is coming from.
        """
        return True

    def leave(self, target: Self = None) -> bool:
        """Leave the current room.

        Args
            target (Room): The room the player is leaving to.
        """
        return True

    def remove_item(self, item: Thing) -> None:
        """Remove an item from the room.

        Args
            item (Thing): The item to remove from the room.
        """

        logger.debug(f"{self.objects}, {self.seen_objects}, {self.hidden_objects}")
        if item in self.objects:
            self.objects.remove(item)
        if item in self.seen_objects:
            self.seen_objects.remove(item)
        if item in self.hidden_objects:
            logger.error(f"Warning: Attempt to remove unseen object from room")

    def present_seen_items(self) -> None:
        """Present the player with a list of items they can see."""

        if self.seen_objects != []:
            output(f"[green]You see the following objects in[/green] {self.article} [cyan]{self.name}[/cyan]:")
            for item in self.seen_objects:
                output(f" - {item.article} [yellow]{item.name}[/yellow]")
        else:
            output("[green]There is nothing here.[/green]")

    def present_room(self, player: "Player", description: bool, items: bool) -> None:
        """Present the player with information about the room and mark it as visited."""

        if player.has_moved:
            move_state = "now"
            player.has_moved = False
            self.display_image()
        else:
            move_state = "still"
        output(f"\n[green]You are {move_state} {self.prep} {self.article}[/green] [cyan]{self}[/cyan]")
        self.present_npcs()
        if description:
            output(f"\n{self.description}")
        if items:
            self.present_seen_items()
        player.seen_rooms.append(self)

    def add_npc(self, npc: NPC) -> None:
        """Add an NPC to the room.
        
        Args
           npc (NPC) : The NPC to add.
        """
        self.npcs.append(npc)
        if npc.name in self._npc_lookup:
            raise ValueError(f"NPC {npc.name} already exists")

    def present_npcs(self) -> None:
        """Present the player with a list of NPCs they can see."""

        if self.npcs != []:
            output(f"[green]You see the following people in {self.article}[/green] {self.name}:")
            for npc in self.npcs:
                output(f" - {npc.article} [blue]{npc.name}[/blue]")
        else:
            output("There is no one here.")


class Direction(Enum):
    """Represents a direction of a path."""

    ONEWAY = 0
    TWOWAY = 1


class Path(BaseObject):
    """Represents a path between two rooms or locations."""

    def __init__(self, name: str, description: str, start: Room, end: Room, direction: Direction = Direction.TWOWAY,
                 verb: str = "walk along", prep: str = "to", article: str = "the", prefix: str = "") -> None:
        """Create a new Path object."""

        super().__init__(name, description)
        self.start: Room = start
        self.end: Room = end
        self.direction: Direction = direction
        self.verb: str = verb
        self.prep: str = prep
        self.article: str = article
        self.prefix: str = prefix

    def connected(self, room: Room) -> bool:
        """Check if the path is connected to a room."""

        if self.direction == Direction.TWOWAY:
            return self.start == room or self.end == room
        else:
            return self.end == room

    def other_room(self, room:Room) -> Room:
        """Return the other room connected to this path."""

        if self.start == room:
            return self.end
        else:
            return self.start

    def id(self) -> str:
        """Return the ID of this path."""
        return str(inspect.currentframe().f_locals["self"])

    def __repr__(self) -> str:
        """Return a string representation of this path."""
        direction = "<->"
        if self.direction == Direction.ONEWAY:
            direction = "->"
        classname = type(self).__name__
        return f"{classname}({self.name}: {self.start} {direction} {self.end}, {self.location})"

    def __format__(self, spec) -> str:
        """Return a string representation of this path."""

        return self.name
