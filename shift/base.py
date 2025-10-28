import os
import logging
import random
from enum import Enum
from copy import deepcopy

from rich.console import Console
from term_image.image import from_file, BlockImage
from term_image.exceptions import InvalidSizeError, RenderError, TermImageError

console = Console(highlighter=None)

logger = logging.getLogger(__name__)

def output(what: str, error: bool = False) -> None:
    """Function to output feedback to the user"""
    
    if error is True:
        what = f"[red]{what}"
    
    console.print(what, style="white")

ansi_dict = {
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "magenta": "\033[95m",
    "cyan": "\033[96m",
    "white": "\033[97m",
    "red_bg": "\033[41m",
    "green_bg": "\033[42m",
    "yellow_bg": "\033[43m",
    "blue_bg": "\033[44m",
    "magenta_bg": "\033[45m",
    "cyan_bg": "\033[46m",
    "white_bg": "\033[47m",
    "black": "\033[30m",
    "black_bg": "\033[40m",
    "white_bg": "\033[47m",    
    "reset": "\033[0m",
    "bold": "\033[1m",
    "underline": "\033[4m",
    "blink": "\033[5m",
    "reverse": "\033[7m",
    "invisible": "\033[8m",
    "strikethrough": "\033[9m",
}

# Function to replace tags with ANSI codes
def replace_tags(text):
    parts = []
    style_stack = []

    i = 0
    while i < len(text):
        if text[i] == '[':
            # Find the closing bracket for the tag
            end_tag_index = text.find(']', i)
            if end_tag_index != -1:
                tag_content = text[i + 1:end_tag_index].strip()
                if tag_content.startswith('/'):  # Closing tag
                    tag_name = tag_content[1:].strip()
                    if tag_name in ansi_dict:
                        # Pop the last style from the stack
                        if style_stack and style_stack[-1] == ansi_dict[tag_name]:
                            style_stack.pop()
                        parts.append(ansi_dict['reset'])  # Reset for closing tags
                        # Reapply active styles
                        for active_style in style_stack:
                            parts.append(active_style)
                else:  # Opening tag
                    tags = tag_content.split()
                    for tag in tags:
                        if tag in ansi_dict:
                            parts.append(ansi_dict[tag])
                            style_stack.append(ansi_dict[tag])
                i = end_tag_index + 1
                continue
        
        # If no tag is found, just add the current character
        parts.append(text[i])
        i += 1

    # Final reset at the end to avoid affecting terminal output
    return ''.join(parts) + ansi_dict['reset']

# Example usage
#input_text = "[green red_bg bold]This is a test[/bold] more bold red-background text[/red_bg] normal text"
#output_text = replace_tags(input_text)
#print(output_text)  # Print the output with ANSI codes


#def output(what: str, error: bool = False) -> None:
#    """Function to output feedback to the user"""
#
#    print(replace_tags(what))

def get_uniqueness(object, search):
    """Find out if key is unique in a dictionary"""

    things = []

    for key in object:
        if key.startswith(search):
            things.append(key)
    
    if len(things) == 1:
        return True, things[0]
    else:
        return False, things


def list_options(options):
    if len(options) == 0:
        output("[red]No options available with your input.[/red]")
        return
    output("[red]Your input was ambiguous.[/red] Please pick one of the following options:")
    for option in options:
        output(f" - [cyan]{option}[/cyan]")


class ImageMode(Enum):
    """Enum for the image mode of an object"""
    GRAPHIC = 1
    BLOCKS = 2


class BaseObject:
    """Base class for all objects in the game"""

    # player = None
    # room_graph = None

    image_mode = ImageMode.BLOCKS

    def __init__(self, name: str, description: str, room=None, image_width=120) -> None:
        """Create a new BaseObject.
        
        Args
            name (str): The name of the object.
            description (str): A description of the object.
        """

        self.name = name
        self.description = description  # str
        self.room = None
        self.images = {}
        self.image_width = 120

        self.load_images()
        
    def __repr__(self) -> str:
        """Return a string representation of the room."""

        return f"{type(self)} '{self.name}'"

    def load_images(self):
        """Load the images for this object"""

        # First try loading a single image
        classname = type(self).__name__.lower()
        number = 0
        while True:
            filename = f"resources/images/{classname}/{BaseObject.slugify(self)}_{number}.png"
            logger.debug(f"Checking for image {filename}")
            if os.path.exists(filename):
                self.load_image(filename, number)
                number += 1
            else:
                break
        
        if number == 0:
            logger.debug(f"No images found for object {self}")

    def load_image(self, filename, number):
        logger.debug(f"Loading image {filename}")
        if self.image_mode == ImageMode.GRAPHIC:
            image = from_file(filename)
        else:
            image = BlockImage.from_file(filename)
            
        image.set_size(width=self.image_width)
        self.images[number] = image

    def display_image(self, random_image=True):
        if self.images != {}:
            if random_image is True:
                image = random.choice(list(self.images.values()))
            else:
                image = self.images.values()[0]
            logger.debug(f"Showing image")
            try:
                image.draw(h_align="left", pad_height=-5, cached=True)
            except RenderError as e:
                logger.error(f"Error during image display. {e=}")
            except InvalidSizeError:
                output("Your terminal emulator's window isn't big enough to display images. See the 'help terminal' command for more information.")
            except TermImageError as e:
                logger.error(f"Error during image display. {e=}")
                output("Your terminal emulator is not supported and cannot display images. Consider changing it to a supported one. Use the 'help terminal' command for more information.")
        else:
            logger.debug("No images for this room")

    def __format__(self, spec: str) -> str:
        """Format the object for printing."""

        return self.name

    def __getstate__(self):
        state = self.__dict__.copy()
        state.pop('images', None)
        return state

    def __setstate__(self, state):
        for prop_name in state:
            setattr(self, prop_name, state[prop_name])
        setattr(self, "images", {})
        #logger.debug(f"{self=} {dir(self)=}")
        self.load_images()


    def slugify(self) -> str:
        """Return a string representation of the object's name."""
        return self.name.lower().replace(" ", "_").replace("(", "_").replace(")", "_").replace("-", "_").replace(":", "_")

    def set_room(self, room: "Room") -> None:
        """Set the room that this object is in."""

        self.room = room