
from shift.things import Thing
from shift.room import Room
from shift.base import output

import logging
logger = logging.getLogger(__name__)

class MaintenanceDoor(Thing):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(name="maintenance door", description="A sturdy metal door. It has a lock.", *args, **kwargs)

    def toggle_lock(self) -> None:
        """Unlock the door with a key."""
        state = self.room.state.get('locked', None)
        if state is False:
            self.room.state['locked'] = True
            output("You lock the maintenance door with the key.")
        elif state is True:
            self.room.state['locked'] = False
            output("You unlock the maintenance door with the key.")
        
        
class MaintenanceDoorKey(Thing):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(name="Key", description="A key.", prep="on ", *args, **kwargs)
        self.applicable = True
        self.targets = [MaintenanceDoor]

    def use(self, target_item) -> None:
        """Use the key to open a door."""
        if isinstance(target_item, MaintenanceDoor):
            target_item.toggle_lock()
            output(f"You use {self.article} {self.name} {self.prep}{target_item.article} {target_item.name}.")
        else:
            output("You can't use that here.", error=True)

class Maintenance(Room):

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.maintenance_door = MaintenanceDoor(weight=0, size=Size.LARGE)
        self.shelf = Shelf(weight=250, size=Size.LARGE)
        self.key = MaintenanceDoorKey(weight=0.01, size=Size.SMALL)
        self.objects = [self.maintenance_door, self.shelf, self.key]
        self.seen_objects = [self.maintenance_door, self.shelf]
        self.hidden_objects = [self.key]
        self.state['locked'] = False
    
    def enter(self, source) -> bool:
        logger.debug(self.state)
        if self.state.get('locked', False) is False:
            output("[yellow]The door slams shut behind you.[/yellow][red] You're trapped![/red]")
            self.state['locked'] = True
            return True
        else:
            output("[yellow]The door is locked shut, you'll have to find another way through.[/yellow]")
            return False
        
    def leave(self, target) -> bool:
        logger.debug(self.state)
        if self.state.get('locked', False) is True:
            output("The door is locked. You can't leave.")
            return False
        else:
            output("You open the door and leave the maintenance room.")
            output("[yellow]The door slams shut behind you![/yellow]")
            self.state['locked'] = True
            return True

