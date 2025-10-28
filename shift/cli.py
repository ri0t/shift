import asyncio
import click
import inquirer
import logging

from shift.universe import Universe
from shift.base import BaseObject, output
from shift.player import Player

from shift.options import get_options
from shift.server import start_server
from shift.loader import c_game, prepare_universe

matplotlib_logger = logging.getLogger("matplotlib")
matplotlib_logger.setLevel(logging.WARNING)
asyncio_logger = logging.getLogger("asyncio")
asyncio_logger.setLevel(logging.WARNING)
pil_logger = logging.getLogger("PIL.PngImagePlugin")
pil_logger.setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

DEBUG = False

def configure_logging(log_level, filename=None):
    """Configure logging for the application."""

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - [%(name)s] - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        )

    if log_level <= 10:
        logging.info(f"Logging is set to {log_level} level.")


@click.group()
@click.option('--log-level', default='INFO', help='Set the logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)')
@click.option('--log-filename', '-l', type=click.Path(), help='Log file name', default='/tmp/shift.log')
@click.option('--debug', '-d', default=False, help='Enable Debug mode', is_flag=True)
def cli(log_level, log_filename, debug):
    """The main command group."""

    if debug:
        # Enable logging as well, can be overriden by --log-level again
        global DEBUG
        DEBUG = True
        configure_logging(logging.DEBUG, log_filename)

    # Convert the log level string to the corresponding logging level
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Configure logging
    configure_logging(level, log_filename)
    

@cli.command()
@click.option("--initial-room", "--room", "-r", type=str, default="")
@click.option("--test-model", "--model", "-r", type=str, default="")
def interactive(initial_room, test_model) -> None:
    """Run the game interactively."""

    global DEBUG

    if test_model == "test":
        universe = test()
    else:
        universe = c_game()

    universe.debug = DEBUG

    data = "NOT SAVED YET"
    while data is not None:
        logger.debug("Beginning interactive round")
        data = universe.interactive(initial_room)
        if isinstance(data, Universe):
            logger.debug("Loaded a new state, reengaging")
            universe = data
        else:
            logger.debug("Not loading, quitting interactive loop")


@cli.command()
def render_graphs() -> None:
    """Render the graphs of the rooms and paths."""
    logger.debug("Rendering graphs")
    universe = prepare_universe()
    universe.render_graphs()
    logger.debug("Done rendering graphs")

def list_rooms() -> None:
    """List the rooms in the game."""
    logger.debug("Listing rooms")
    universe = prepare_universe()
    for room in universe.room_graph.nodes():
        output(room)

@cli.command(name="list-rooms")
def cli_list_rooms() -> None:
    """List the rooms in the game."""
    logger.debug("Listing rooms")
    
    list_rooms()


@cli.command()
@click.argument("name")
def test_npc(name) -> None:
    """
    Test the creation of a new NPC and start a dialog with them.
    """
    player = Player("Testplayer", "A dialog testing player character")
    npc = NPC(name, "A random NPC")
    npc.talk(player)


@cli.command()
def test_game_options() -> None:
    """
    Test the configuration of the game.
    """

    global DEBUG

    settings = get_options(None, debug=DEBUG)
    output(settings)

@cli.command()
def todo() -> None:
    """Output the internal TODO list."""
    output(TODO)

@cli.command()
@click.option('--port', '-p', default=8022)
@click.option('--interface', '-i', default='127.0.0.1')
def serve(port, interface):
    """Runs an asyncssh server that loads up the game with these arguments:

    c-game.py --interactive
    """
    loop = asyncio.new_event_loop()

    try:
        loop.run_until_complete(start_server(interface, port))
    except (OSError, asyncssh.Error) as exc:
        sys.exit('Error starting server: ' + str(exc))

    loop.run_forever()

