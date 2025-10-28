import logging

import lark
import inquirer

from shift.base import BaseObject, output
from shift.player import Player
from shift.quests import Quest
from shift.dialogs import SprichTransformer, prepare_dialog
from shift.things import Thing

logger = logging.getLogger(__name__)


class NPC(BaseObject):
    """A single NPC in the game"""
    
    def __init__(self, name:str, description:str, article:str="a", response:str=None) -> None:
        """Create a new NPC object."""
        super().__init__(name, description)
        self.article:str = article
        self.response:str = response
        self.inventory = {}
        self.quests:Dict[Quest] = {}
        self._quest_accepted:bool = False
        self.dialog = {}

        self.load_dialogs()

    def load_dialogs(self):
        """Load the NPC's dialog from a file."""
        
        try:
            with open(f"npcs/{self.slugify()}.dialog") as f:
                raw_dialog = f.read()
                logger.debug(f"Loaded dialog for {self.name}")
        except FileNotFoundError as e:
            if self.response is None:
                logger.warning(f"No dialog or standard response found for {self.name}: {e}")
            return

        if not raw_dialog.endswith("\n"):
            raw_dialog += "\n"
        self.dialog = prepare_dialog(raw_dialog)

    def reset(self) -> None:
        """Reset the NPC's state to its initial values."""
        pass

    def add_object(self, item:Thing) -> None:
        """Add an item to the NPC's inventory.

        Args
           item (Item): The item to add to the NPC's inventory.
        """
        self.inventory[item.name] = item

    def add_quest(self, quest:Quest) -> None:
        """Add a quest to the NPC's list of quests.
        
        Args
           quest (Quest): The quest to add to the NPC's list of quests.
        """

        self.quests[quest.name] = quest

    def talk(self, player:Player) -> None:
        """Talk to an NPC.
        
        Args
            player (Player): The player object talking to the NPC.
        """

        def evaluate_condition(condition):
            variable_name, rest = condition.split(" ", maxsplit=1)
            if variable_name.startswith('player'):
                
                variable = variable_name[7:]
                if variable == 'money':
                    variable = player.money
                elif variable == 'has':
                    thing_name = rest
                    logger.debug(f"Checking if player has thing {thing_name}")
                    return player.has_item(thing_name)
                else:
                    variable == player.state.get(variable_name, None)

                comparison, value = rest.split(" ")
                try:
                    value = int(value) # Try casting to int - if that fails leave as string
                except ValueError:
                    pass


                logger.debug(f"{variable_name} {comparison} {variable}")
                if comparison == "==":
                    return variable == value
                elif comparison == "!=":
                    return variable != value
                
                if type(value) != int:
                    logger.debug("Cannot compare non integer values numerically")
                    return False
            
                if comparison == ">":
                    return variable > value
                if comparison == ">=":
                    return variable >= value
                if comparison == "<":
                    return variable < value
                if comparison == "<=":
                    return variable <= value            

            return False
                    

        state = "+"
        done = False

        while not done:
            segment = self.dialog[state]
            logger.debug(segment)

            for counter, action in enumerate(segment['actions']):
                logger.debug(action)
                if action['type'] == 'instant':
                    condition = action.get('condition', None)
                    if condition:
                        logger.debug(condition)
                        result = evaluate_condition(condition)
                        logger.debug(result)
                        if result:
                            logger.debug("Branching to next segment")
                            state = action['next']
                            break
                    else:
                        logger.debug("Fallback action")
                        state = action['next']
                        logger.debug(f"state: {state}")
                        break
                elif action['type'] == 'function':
                    name = action['name']
                    arguments = action['params']

                    if name == 'take_money':
                        player.money -= arguments[0]
                    elif name == 'give':
                        item_name = arguments[0]
                        if item_name in self.inventory:
                            item = self.inventory[item_name]
                            del self.inventory[item_name]
                            player.inventory.append(item)
                        else:
                            logger.error(f"The NPC doesn't have that item: {item_name}")
                    elif name == 'quest':
                        quest_name = arguments[0]
                        if quest_name in self.quests:
                            player.add_quest(self.quests[quest_name])
                        else:
                            logger.error(f"This quest doesn't exist: {quest_name}")
                    
                elif action['type'] == 'message':
                    output(action['text'])

                options = segment.get('options', None)
                logger.debug(options)
                if options is None or len(options) == 0:
                    logger.debug(f"{counter}, {len(segment['actions'])}")
                    if counter+1 == len(segment['actions']):
                        logger.debug("No more options")
                        done = True
                        break            
                else:
                    logger.debug("We have some options")
                    reply_state = {}

                    for option in options:
                        reply_state[option['text']] = option['next']

                    questions = [
                        inquirer.List(
                            'response',
                            message="How do you respond?",
                            choices=reply_state.keys(),
                        ),
                    ]
                    answer = inquirer.prompt(questions)['response']
                    
                    output(f"You say to {self.article} {self.name}: {answer}")
                    state = reply_state[answer]