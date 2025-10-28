import logging

from shift.things import Thing
from shift.base import output

logger = logging.getLogger(__name__)


class Shelf(Thing):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(name="shelf", description="A sturdy metal shelf.", *args, **kwargs)
        logger.debug(f"Shelf initialized, {self}")

    def examine(self, room, player=None) -> None:
        """Examine a specific item in the current room."""
        super().examine(room, player)
        output(f"While examining the shelf, you find a small key.")
        
        room.hidden_objects.remove(room.key)
        room.seen_objects.append(room.key)
