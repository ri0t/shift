import logging

import inquirer

from shift.base import BaseObject, output
from shift.things import Thing
from shift.dialogs import prepare_dialog

logger = logging.getLogger(__name__)

class QuestCondition(BaseObject):
    """A condition that must be met for a quest to be completed."""

    def __init__(self, name:str, description:str) -> None:
        """Create a new QuestCondition object."""

        super().__init__(name, description)
        self.completed:bool = False

    def complete(self) -> None:
        """Set the condition as completed"""

        logger.debug(f"QuestCondition {self.name} marked as complete")
        self.completed = True

    def check(self, player:"Player") -> None:
        """Check if the condition is met
        
        Args
            player (Player): The player object
        """
        
        raise NotImplementedError("Subclasses must implement this method")

class QuestConditionPlayerEnteredRoom(QuestCondition):
    def __init__(self, name, description, room):
        super().__init__(name, description)
        logger.debug(f"Setting room to {room}")
        self.room = room

    def check(self, player:"Player") -> None:
        logger.debug(f"Checking condition {self} - {player.room} == {self.room}")
        result = player.room == self.room
        if result:
            self.completed = True

        return result

class QuestConditionPlayerHasThing(QuestCondition):
    def __init__(self, name, description, thing):
        super().__init__(name, description)
        self.thing = thing

    def check(self, player:"Player") -> None:
        logger.debug(f"Checking condition {self}")
        result = player.has_item(self.thing)
        if result:
            self.completed = True

        return result

class QuestReward(BaseObject):
    """A reward for completing a quest."""
    pass

class ItemLoss(QuestReward):
    """An item is lost when a quest is completed."""

    def __init__(self, item_name:str) -> None:
        """Create a new ItemLoss object."""
        self.item_name = item_name

    def execute(self, player:"Player") -> None:
        """Execute the item loss.
        
        Args
           player (Player): The player object
        """

        output(f"You lost a quest item: {self.item_name}.")
        player.remove_item(self.item_name)

class ItemGain(QuestReward):
    """An item is gained when a quest is completed."""

    def __init__(self, item:Thing) -> None:
        """Create a new ItemGain object.
        
        Args
           item (Thing): The item to gain.
        """

        self.item = item

    def execute(self, player:"Player") -> None:
        """Execute the item gain.
        
        Args:
           player (Player): The player object
        """

        output(f"You gained a reward: {self.item.name}.")
        player.add_item(self.item)

class Quest(BaseObject):
    """A quest in the game"""

    def __init__(self, name:str, description:str, conditions:list[QuestCondition]=None, rewards:list[QuestReward]=None) -> None:
        """Create a new Quest object.

        Args
           name (str): The name of the quest.
           description (str): A short description of the quest.
           conditions (List[Condition]): The conditions that must be met to complete the quest.
           rewards (List[Reward]): The rewards that are given when the quest is completed.
        """

        super().__init__(name, description)
        if rewards is not None:
            self.rewards:Dict[str, QuestReward] = rewards
        else: 
            self.rewards:Dict[str, QuestReward] = {}
        self.completed:bool = False
        if conditions == None:
            conditions = []
        self.conditions:List[Condition] = conditions

    def add_condition(self, condition:QuestCondition) -> None:
        self.conditions.append(condition)

    def add_reward(self, key, value) -> None:
        """Add a reward to the quest.

        Args
           key (str): The key of the reward.
           value (Reward): The value of the reward.
        """

        self.rewards[key] = value

    def mark_as_complete(self) -> None:
        """Mark the quest as completed."""

        self.completed = True

    def check_conditions(self, player):
        if self.completed:
            return
        result = True
        for condition in self.conditions:
            current_result = condition.check(player)
            result = result and current_result

        if result:
            output(f"[green bold]You completed one of your quests:[/green bold] {self}")
            self.mark_as_complete()
        return result

    def present_details(self) -> None:
        """Present the details of the quest."""

        output(f"Quest: {self.name}")
        output(f"Description: {self.description}")
        for condition in self.conditions:
            flag = "[X]" if condition.completed else "[ ]"
            output(f"{flag} - {condition.name}")
            

class CutScene(Quest):


    def __init__(self, name:str, description:str, conditions:list[QuestCondition]=None, rewards:list[QuestReward]=None, dialog:bool=False) -> None:
        """Create a new Quest object.

        Args
           name (str): The name of the quest.
           description (str): A short description of the quest.
           conditions (List[Condition]): The conditions that must be met to complete the quest.
           rewards (List[Reward]): The rewards that are given when the quest is completed.
           dialog (DialogName): An optional dialog that get's displayed after completion
        """

        super().__init__(name, description, conditions, rewards)
        self.dialog = None

        if dialog is True:
            self.load_dialogs()


    def load_dialogs(self):
        """Load the NPC's dialog from a file."""
        
        try:
            with open(f"cutscenes/{self.slugify()}.dialog") as f:
                raw_dialog = f.read()
                logger.debug(f"Loaded dialog for {self.name}")
        except FileNotFoundError as e:
            if self.description == "":
                logger.warning(f"No dialog or description found for {self=}: {e}")
            return

        if not raw_dialog.endswith("\n"):
            raw_dialog += "\n"
        self.dialog = prepare_dialog(raw_dialog)

    def present_dialog(self, player):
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
                    
                    output(f"You say: {answer}")
                    state = reply_state[answer]

    def check_conditions(self, player):
        if self.completed:
            return
        result = True
        for condition in self.conditions:
            current_result = condition.check(player)
            result = result and current_result

        if result:
            output(f"[green bold]{self.description}[/green bold]")
            self.mark_as_complete()
            if self.dialog is not None:
                self.present_dialog(player)
        return result