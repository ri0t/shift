import os
import sys
import logging
import time
import pickle

import inquirer
import networkx as nx
import matplotlib.pyplot as plt
from networkx.drawing.nx_pydot import graphviz_layout
from prompt_toolkit.completion import WordCompleter, Completer, Completion
from prompt_toolkit.output.vt100 import Vt100_Output
from prompt_toolkit.input.vt100 import Vt100Input
from prompt_toolkit import PromptSession
from prompt_toolkit.styles import Style

from shift.base import BaseObject, output, get_uniqueness, list_options
from shift.room import Room, Path, Direction
from shift.player import Player
from shift.things import Thing, Size
from shift.npcs import NPC
from shift.quests import Quest, QuestCondition, QuestReward, ItemLoss, ItemGain, QuestConditionPlayerHasThing
from shift.options import get_options, get_default_options
from shift.help import HELPTEXT, INTRO, check_swearwords
from shift.maps import Map

logger = logging.getLogger(__name__)

configuration = {}
prompt_style = Style.from_dict({
    'prompt': 'fg:ansiblue bold',
})

class PlayerQuit(Exception):
    pass


class Universe(BaseObject):
    """Main Game World Object"""

    debug = False

    def __init__(self, name, description) -> None:
        """Create a new Universe object."""

        super().__init__(name, description)
        
        self.locations:[str] = []
        self.rooms:[Room] = []
        self.paths:[Path] = []
        self.cutscenes = []
        self.maps = {}
        self.player:Player = Player("John Doe", "A creature fond of industry and drinking")  # Player
        self.state:dict = None
        self.start:Room = None

        self.options = get_default_options()

        self.__playerLocation:str = None
        self.__playerRoom:Room = None
        self.__roomDict:dict = {}
        self.__node_colors:list = []
        logger.debug("Universe setup complete")
        output(INTRO)

    def print_paths(self) -> None:       
        """Print the registered rooms and paths to the console."""

        logger.debug('Room Paths:')
        for room in self.rooms:
            logger.debug(room)
        for path in self.paths:
            logger.debug(path)
        logger.debug("End of Path list")
                
    def add_room(self, room:Room) -> None: 
        """Add a room to the universe.
        
        Args
            room (Room): The room to be added."""

        self.rooms.append(room)
    
    def add_rooms(self, rooms:list[Room]) -> None: 
        """Add a list of rooms to the universe.

        Args
            rooms (list[Room]): The list of rooms to be added.
        """
        
        self.rooms.extend(rooms)

    def add_path(self, path:Path) -> None: 
        """Add a path to the universe.

        Args
            path (Path): The path to be added.
        """

        self.paths.append(path)

    def add_paths(self, paths:list[Path]) -> None: 
        """Add a list of paths to the universe.

        Args
            paths (list[Path]): The list of paths to be added.
        """

        self.paths.extend(paths)

    def add_cutscene(self, cutscene) -> None:
        self.cutscenes.append(cutscene)

    def add_map(self, map:Map) -> None:
        self.maps[map.name] = map

    def set_state(self, content) -> bool:
        """Set the state of the universe to a given content."""
        # returns bool
        pass

    def get_state(self) -> bool:
        """Get the state of the universe."""
        # returns Universe
        pass

    def load_state(self, filename:str) -> bool:
        """Load the state of the universe from a given filename."""
        # returns bool
        pass

    def save_state(self, filename:str) -> bool:
        """Save the state of the universe to a given filename."""
        # returns bool
        pass

    def reset(self) -> None:
        """Reset the universe to its initial state."""
        logger.debug("Resetting Universe")
        self.generate_digraph()
   
        self.__playerRoom = self.start
        self.__playerLocation = self.start.location

        for room in self.rooms:
            room.reset()
            self.__roomDict[str(room)] = room

        for path in self.paths:
            path.location = path.start.location

    def save(self, filename):
        content = pickle.dumps(self)
        with open(filename, "wb") as f:
            f.write(content)

        logger.debug(f"Wrote save game to {filename}")

    def load(self, filename):
        with open(filename, "rb") as f:
            content = f.read()

        data = pickle.loads(content)
        logger.debug(f"Loaded save file from {filename}")
        logger.debug(data)
        return data

    def generate_digraph(self) -> None:
        """Generate a DiGraph of the universe."""
        
        logger.debug("Generating graph..")
        self.__node_colors = []
        room_graph = nx.DiGraph()

        for path in self.paths:
            room_graph.add_edge(path.start, path.end, data=path)
            
            if path.direction == Direction.TWOWAY:
                room_graph.add_edge(path.end, path.start, data=path)

        missing_nodes = [room for room in room_graph.nodes() if room not in self.rooms]
        
        if missing_nodes != []:
            logger.error(f"Some rooms are missing from the graph: {missing_nodes}.") 

        no_exit_nodes = [node for node in room_graph.nodes() if room_graph.out_degree(node) == 0]

        for room in room_graph.nodes():
            color = "blue"    
            if room == self.start:
                color = "green"
            if room in no_exit_nodes:
                logger.warning(f"Room {room} has no exit.")
                color = "orange"
            if room not in self.rooms:
                logger.error(f"Room {room} is missing from the graph.")
                color = "red"
            room_graph.add_node(room, data=room)
            self.__node_colors.append(color)
        
        self.room_graph = room_graph
        logger.debug(f"Graph updated. {len(room_graph)} rooms and {len(self.paths)} paths found.")

    def render_graphs(self) -> None:
        """Render the room graph as a PNG file."""
        if self.room_graph is None:
            # Update graphs
            self.generate_digraph()

        # create a figure with a big size so the labels aren't cut off
        fig, ax = plt.subplots(figsize=(10, 8))
        nx.draw(self.room_graph, with_labels=True, node_color=self.__node_colors, ax=ax)

        # add some padding around the graph
        plt.tight_layout()

        plt.savefig('room_graph.png')
        

    def present_room(self, description:bool=False, items:bool=False) -> None:
        """Present the current room to the player.
        
        Args
           description (bool): Whether to present the room's description.
           items (bool): Whether to present the room's items.
        """
        self.__playerRoom.present_room(self.player, description, items)
        successors = self.room_graph.successors(self.__playerRoom)

        if successors != []:
            output("\n[green]You could move to:[/green]")
            for room in successors:
                path = self.room_graph[self.__playerRoom][room]['data']                            
                output(f" - {room.article} [cyan]{room}[/cyan] via {path.article} [cyan]{path}[/cyan]")
        
    def move_player(self, target_room:Room) -> bool:
        """
        Move the player to the target room.

        Args:
            target_room (Room): The room the player should be moved to.
        """

        successors = list(self.room_graph.successors(self.__playerRoom))
        
        if target_room in successors:
            if target_room.enter(self.__playerRoom) is False:
                output(f"You can't enter that room", error=True)
                return False
            if self.__playerRoom.leave(target_room) is False:
                output(f"You can't leave {self.__playerRoom.article} {self.__playerRoom.name}", error=True)
                return False
            path = self.room_graph[self.__playerRoom][target_room]['data']
            
            output(f"{path.prefix}")

            if self.__playerLocation != target_room.location:
                location_change = f" and are in a new location: [magenta]{target_room.location}[/magenta]."
                self.__playerLocation = target_room.location
            else:
                location_change = "."

            self.__playerRoom = target_room
            output(f"[green]You {path.verb} {path.article} [cyan]{path.name}[/cyan] {path.prep} {target_room.article} [cyan]{target_room.name}[/cyan]{location_change}")
            self.player.has_moved = True
            
            return True

        # If no path is found, we cannot move the player
        logger.warning(f"No path found from {self.__playerRoom.name} to {target_room.name}")
        return False

    def print_position(self) -> None:
        """Print the current position of the player."""
        
        output(f"{self.__playerRoom}")

    def present_map(self) -> None:
        """Prints the map of the current location."""
        output(f"[cyan]{self.__playerLocation}[/cyan]")
        self.maps[self.__playerLocation].display_image()

    def check_cutscenes(self) -> None:
        for cutscene in self.cutscenes:
            cutscene.check_conditions(self.player)

    def change_options(self):
        self.options = get_options(self.options)

    def interactive(self, start:str="") -> None:
        """Interactive method that allows playing the game using a loop and prompts.
        
        Args
           start (str): The name of the room to start in. Defaults to universe.start if no start is provided here.
        """
        
        if start != "":
            logger.debug(self.__roomDict.keys())
            if start not in self.__roomDict:
                logger.warning(f"{start} is not a valid room")
                list_rooms()
                return
            room:Room = self.__roomDict[start]
            self.start = room
            output(f"[yellow]You're starting elswhere:[/yellow] {room}")

        if self.__playerRoom == None:
            self.__playerRoom = self.start

        class Size():
            __slots__ = ['columns', 'rows']


        def get_size():
            size = Size()
            size.columns, size.rows =  os.get_terminal_size()[0], os.get_terminal_size()[1] - 2
            return size
        
        # Create a session
        session = PromptSession(
            output=Vt100_Output(stdout=sys.stdout, get_size=get_size),
            input=Vt100Input(stdin=sys.stdin)
        )

        while True:
            try:
                return self.interact(session)
            except (KeyboardInterrupt, EOFError):
                output("Please enter [bold white]quit[/bold white] to quit the game.")
                continue
            except PlayerQuit:
                sys.exit(0)

    def interact(self, session):
        while True:
            logger.debug(f"{self.player.room=} {self.__playerRoom=}")
            self.player.room = self.__playerRoom
            
            # Present player's current position
            if len(self.player.history) == 0 or not self.player.history[-1] == 'look':
                self.present_room(False, False)
            current_room = self.__playerRoom

            self.player.check_quest_conditions()
            self.check_cutscenes()
            connected_rooms = self.room_graph.successors(self.__playerRoom)

            verbs = [
                'drop', 'examine', 'history', 'help', 'inventory', 'look', 'move', 
                'quests', 'quit', 'take', 'talk', 'use'
            ]
            objects = list(key for key, item in current_room._item_lookup.items() if item in current_room.seen_objects)
            npcs = list(current_room._npc_lookup.keys())

            room_lookup = {str(room): room for room in connected_rooms}

            # Create completers for verbs and objects
            verb_completer = WordCompleter(verbs, ignore_case=True)
            object_completer = WordCompleter(objects, ignore_case=True)
            #npc_completer = WordCompleter(npcs, ignore_case=True)

            logger.debug(f"Connected rooms: {room_lookup.keys()}")
            room_completer = WordCompleter(room_lookup.keys())

            class VerbObjectCompleter(Completer):
                def get_completions(self, document, complete_event) -> Completion:
                    # Split the input text into words
                    words = document.text.split()
                    
                    # Determine the current word being typed
                    current_word = document.get_word_before_cursor()
                    
                    if len(words) == 0:  # Only the verb is being typed
                        for verb in verbs:
                            yield Completion(verb+" ", start_position=-len(current_word))
                    elif len(words) >= 1:  # The object is being typed
                        if words[0] in ["use", "examine", "take", "drop"]:
                            for obj in objects:
                                if obj.startswith(current_word):
                                    yield Completion(obj, start_position=-len(current_word))
                        elif words[0] == "talk":
                            for npc in npcs:
                                if npc.startswith(current_word):
                                    yield Completion(npc, start_position=-len(current_word))
                        elif words[0] == "move":
                            for room in room_lookup.keys():
                                if room.startswith(current_word):
                                    yield Completion(room, start_position=-len(current_word))
                        if " " not in document.text:
                            for verb in verbs:
                                if verb.startswith(current_word):
                                    yield Completion(verb+" ", start_position=-len(current_word))
                    
            # Prompt user for input
            user_input = session.prompt(
                '> ', 
                style=prompt_style,
                completer=VerbObjectCompleter(), 
                enable_history_search=True,
            )
            
            command = user_input.lower()
            swear_check = check_swearwords(user_input)
            if swear_check is not None:
                output(swear_check)
                continue
            
            self.player.history.append(user_input)

            if command.startswith("quit"):
                if self.debug is True:
                    raise PlayerQuit
                really_quit = session.prompt(
                    "Are you sure you want to quit? (y/N) ", style=prompt_style, enable_history_search=False
                )
                if really_quit.lower() in ("y", "yes", "j", "ja"):
                    output("[bold red]Hope you had fun! I know i did. Goodbye![/bold red]")
                    raise PlayerQuit
                continue
            elif command.startswith('history'):
                output(f"Your commands so far:\n{self.player.history}")
                continue
            elif command.startswith('help'):
                # Present help text
                keyword = user_input[5:].lower()
                if keyword not in HELPTEXT:
                    output("There is no such topic. Available help topics are:", error=True)
                    for item in HELPTEXT.keys():
                        output(f"- [bold white]{item}[/bold white]")
                else:
                    output(HELPTEXT[keyword])
                continue
            elif command.startswith('options'):
                self.change_options()
                continue
            elif command.startswith('look'):
                # Present player's current room
                self.present_room(description=True, items=True)
                continue
            elif command.startswith('map'):
                # Present player's current map
                self.present_map()
                continue
            elif command.startswith('examine'):
                # Examine specified item in current room
                target_item_name = user_input[8:].strip()
                
                # Check if item exists in current room
                try:    
                    target_item = self.__playerRoom._item_lookup[target_item_name]                    
                    target_item.examine(self.__playerRoom, self.player)
                except KeyError:
                    logger.warning(f"Unknown examination target: {target_item_name}")
                    logger.debug(current_room._item_lookup.keys())

                continue
            elif command.startswith('take'):
                # Take specified item in current room
                target_item_name = user_input[5:].strip()

                # Check if item exists in current room
                try:    
                    target_item = self.__playerRoom._item_lookup[target_item_name]
                    target_item.take(current_room, self.player)
                except KeyError:
                    logger.warning(f"Unknown item: {target_item_name}")
                continue
            elif command.startswith('drop'):
                # Drop specified item in current room
                target_item_name = user_input[5:].strip()
                logger.error("Drop not implemented")
                continue
            elif command.startswith('use'):
                # Use specified item in current room
                target_item_name = user_input[4:].strip()
                if target_item_name in self.player._item_lookup:
                    target_item = self.player._item_lookup[target_item_name]
                    output(f'Using {target_item_name}')
                    if target_item.applicable:
                        # ask player on what object they want to use the item
                        targets = list(self.player._item_lookup.keys()) + list(self.__playerRoom._item_lookup.keys())
                        logger.debug(targets)
                        completer = WordCompleter(targets)
                        application_target_name = session.prompt(
                            f'Select which item you would like to use {target_item.name} on: ', 
                            completer=completer, 
                            enable_history_search=True,
                        )
                        try:
                            application_target = self.__playerRoom._item_lookup[application_target_name]
                            target_item.use(application_target)                        
                        except KeyError:
                            output(f"That is an unknown item: {application_target_name}", error=True)
                else:
                    logger.warning(f"Unknown use item: {target_item_name}")
                continue
            elif command.startswith('inventory'):
                self.player.present_inventory()
                continue
            elif command.startswith('quests'):
                argument = command[7:]
                show_done = argument == 'done'
                self.player.present_quests(show_done)
                continue
            elif command.startswith('look'):
                # Look at current room
                output(self.__playerRoom.description)
                continue
            elif command.startswith('talk'):
                npc_name = user_input[5:].strip()
                try:
                    npc = self.__playerRoom._npc_lookup[npc_name]
                    if isinstance(npc, NPC):
                        npc.talk(self.player)
                    else:
                        logger.warning(f"Not actually an NPC instance: {npc_name}")
                except KeyError:
                    output(f"That is an unknown person: '{npc_name}'", error=True)
                continue
            elif command.startswith('fast'):
                logger.debug("Initiating fast travel")
                subgraph = self.room_graph.subgraph(self.player.seen_rooms)            

                room_name = " ".join(user_input.split(' ', maxsplit=1)[1:]).strip()
                if room_name not in self.__roomDict:
                    output("That place doesn't exist.", error=True)
                    logger.debug(self.__roomDict)
                    continue
                target_room = self.__roomDict[room_name]
                if target_room not in subgraph:
                    output("You don't know that place.", error=True)
                    continue
                
                route = nx.shortest_path(subgraph, self.__playerRoom, target_room)
                logger.debug(route)
                interrupted = False
                if route is not None:
                    for step in route[1:]:
                        logger.debug(f"{step.name} -> {target_room.name}")
                        time.sleep(1)
                        if self.move_player(step) is False:
                            output("[yellow]Your fast travel route has been interrupted![/yellow]")
                            interrupted = True
                    if not interrupted:
                        output("[green]You have arrived at your destination![/green]")
                else:
                    output(f"There's no way to get from {self.__playerRoom.name} to {target_room.name}", error=True)
                continue
            elif command.startswith('move'):                
                # Try to move player to specified room
                room_name = " ".join(user_input.split(' ')[1:]).strip()
                logger.debug(f"Moving to {room_name}, we're in {self.__playerRoom}")
                if room_name == self.__playerRoom:
                    output("[red]You're already there.[/red]")
                    continue
                target_room = None
                try:
                    target_room = room_lookup[room_name]
                except KeyError:
                    unique, things = get_uniqueness(room_lookup, room_name)
                    if unique is True:
                        target_room = room_lookup[things]
                    elif len(things) > 1:
                        list_options(things)

                if target_room is not None:
                    self.move_player(target_room)
                else:
                    output("There is no such room, check your spelling and consider using autocompletion.", error=True)
                continue
            elif command.startswith('save'):
                self.save("test.save")
                continue
            elif command.startswith('load'):
                content = self.load("test.save")
                logger.debug(f"Returning new state to outer loop. {content=}")
                return content                
            else:
                output(HELPTEXT['what'])
            
        # End of interactive loop
