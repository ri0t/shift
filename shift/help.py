import logging

from shift.base import output

logger = logging.getLogger(__name__)

INTRO = """
[cyan bold]Welcome to c-game![/cyan bold]

[gray](C) 2025 riot@c-base.org[/gray]

c-game is a fictional interactive game in the c-base universe.
To play the game use the command line interface (CLI) by typing commands in 
your terminal.

Type [blue]help[/blue] for a list of commands.

[yellow]If you like this game, please consider donating.
Donate at [/yellow][blue underline]https://patreon.com/user?u=29020487[/blue underline]
———————————————————————————————————————————————————————————————————"""


HELPTEXT = {
    "": """[bold white]Help[/bold white]
Enter '[blue]help[/blue]' to see this help text.

If [bold]completion[/bold] is enabled (it is by default), you can use [bold]<TAB>[/bold] to 
autocomplete most of the commands and their arguments. See [bold]help tab[/bold] for more details..
You can also use the [bold]arrow keys (⬆️ and ⬇️) to scroll through your command history. 

Available commands:

help                - show this list of commands
quit                - quit the game
look                - look around you
move <room>         - go to another room
fast <room>         - fast travel to a (previously visited!) location
inventory           - show what you have in your inventory
take <item>         - take an item from the current room
drop <item>         - drop an item in your inventory
use <item>          - use an item in your inventory or in the current room
examine <item>      - examine an item in your inventory or in the current room
examine <npc>       - examine an NPC
talk <npc>          - talk to an NPC
quests \[done]       - show active quests, add "done" to see completed quests, too

""",
    "terminal": """[bold white]Supported Terminals[/bold white]

Currently the following terminals are known to work properly:
* apple terminal
* alacritty
* iterm
* konsole
* kitty
* xterm
* putty
* windows terminal

Terminals that have been observed to not work properly:
* android connnectbot

If your's is not listed, please let us know in the issue tracker or by mail.

""",
    "support": """[bold white]Support[/bold white]
[bold]Thanks for your interest in supporting this project![/bold]

If you'd like to donate, you can do so through one of the following ways:
* [bold green]Patreon[/bold green]: [blue underline]https://patreon.com/user?u=29020487[/blue underline]
* [bold green]LiberaPay[/bold green]: [blue underline]https://liberapay.com/riot[/blue underline]
* [bold green]Bitcoin[/bold green]: [blue]1Ku1X5WUmkRoeouoemcK5zXBArwnbCmpz5[/blue]

Contributing in other ways:
* [bold green]GitHub Issues[/bold green]: WiP (The game engine is not yet published)
* [bold green]Translations[/bold green]: WiP (They're planned but need to be implemented first)

If you'd like to support c-base, check out our donations page:
[blue underline]https://www.c-base.org/cv50f/[/blue underline]

""",
    "tab": """[bold white]Tab completion[/bold white]

- You can (and should) use tab to autocomplete commands and their arguments.
- To use tab completion, either
    - type tab on an empty prompt to get a list of verbs (commands) and select one
    - type an initial letter (or a few) and tab to complete the argument
- When you've completed a command that accepts an argument (e.g. move)
    - type tab to get a list of possible arguments and select one
    - type the initial letters of a known argument and tab to complete it
- If you press tab while your prompt is not unique, you'll get a list of
  available commands or arguments.
- You can also use your arrow keys (up and down) to go through the list of
previous commands you've used in the game.

Did you know, that this works on most shells on most operating systems too?
Now, equipped with this power, you too can become a hacker!

""",
    "what": """[bold white]What?[/bold white]
Maybe try [bold white]help[/bold white] or [bold white]help tab[/bold white]?
""",
}

SWEARS_KEYWORDS = {
    "rm-rf": ["rm -rf", "del ", "rmtree", "rmdir", "unlink"],
    "shellbomb": [":()"],
    "exec": ['exec', 'execute', 'subprocess', 'fork'],
    "escaping": ["\'", "\"", ";", "\\"],
    "shell": ['shell', 'bash', 'bin/sh', 'zsh'],
    "swearing": ['ass', 'asshole', 'bitch', 'cunt', 'dick', 'fag', 'fuck', 'goddamn', 'god damn', 'motherfucker', 'piss', 'shit', 'tits', 'twat', 'whore', 'wtf', 'you bitch', 'you fucker', 'you motherfucker', 'you whore'],
}

SWEARS = {
    "rm-rf": "Yeah, thanks. Try that on your machine.",
    "shellbomb": "You think i'd fall for that? Think again.",
    "exec": "Why don't you try that on some other machine?",
    "escaping": "You're not escaping. You're just trying to get out of here. Might boot ya later.",
    "shell": "You're not bashing. You're just trying to get out of here. Might boot ya later.",
    "swearing": "You kiss your mother with that mouth?",
}


def check_swearwords(input_text: str) -> [str, None]:
    """Check if input text contains any swearwords and return the appropriate response"""
    logger.debug(f"Checking if input text contains any swearwords: {input_text}")
    for category, swearwords in SWEARS_KEYWORDS.items():
        if any(word.lower() in input_text.split(" ") for word in swearwords):
            logger.debug(f"Found a swearword: {swearwords}")
            return f"[red bold]{SWEARS[category]}[/red bold]\n"

    return None


def test_help_texts():
    for key, value in HELPTEXT.items():
        output(80*"-" + f"\n{key}:\n {value}")

if __name__ == "__main__":
    test_help_texts()
