import csv
import click
import logging

from shift.room import Room, Path
from shift.npcs import NPC
from shift.things import Thing, Size

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - [%(name)s] - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    )
logger = logging.getLogger(__name__)  # Create a logger for this module

def generate_rooms(csv_file):
    # Create a dictionary to store the rooms and their attributes
    rooms = {}
    object_lookup = {}

    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            room_name = row['roomname']
            description = row['description']
            location = row['location']

            # Initialize the room object
            room = Room(name=room_name, description=description, location=location)
            object_name = room.slugify() #f"{location}_{room_name}".lower()
            #object_name = object_name.replace("-", "_").replace(" ", "_").replace("(", "").replace(")", "").replace(":", "")
            if object_name in rooms:
                logger.error(f"Duplicate object name: {object_name} {room=}")
                break
            rooms[object_name] = room
            object_lookup[room_name] = object_name


    return rooms, object_lookup

def generate_room_code(rooms):
    # Generate code to add the rooms to the universe
    output = ''
    for key, room in rooms.items():
        output += f'{key} = Room(name="{room.name}", description="{room.description}", location="{room.location}")\n'

    room_names = ", ".join(rooms.keys())
    output += f"\nuniverse.add_rooms([{room_names}])\n"

    return output

def generate_path_code(csv_file, rooms, room_lookup):
    # Create a dictionary to store the paths and their attributes
    paths = {}

    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            from_room = row['roomname']
            connections = row['connections']
            location = row['location'].replace("-", "_")
            location = location.replace(" ", "_")

            path_names = row['connectionnames'].split(',')
            # Initialize the path object
            for i, to_room in enumerate(connections.split(',')):
                path_name = path_names[i]
                object_name = location.lower() + "_" + path_name.lower().replace(" ", "_").replace("-", "_")
                path = Path(name=path_name, description=row['description'],
                            start=room_lookup[to_room], end=room_lookup[from_room])
                path.location = location

                paths[f"{object_name}"] = path

    # Generate code to add the paths to the universe
    output = ''
    for key, path in paths.items():
        output += f'{key} = Path(name="{path.name}", description="{path.description}", start={path.start}, end={path.end})\n'

    room_names = ", ".join(paths.keys())
    output += f'\nuniverse.add_paths([{room_names}])\n'

    return output

def generate_code(csv_file):
    # Generate code to instantiate the rooms and their connections
    rooms, room_lookup = generate_rooms(csv_file)
    room_code = generate_room_code(rooms)
    path_code = generate_path_code(csv_file, rooms, room_lookup)

    # Combine the two blocks of code
    output = room_code
    output += "\n" + path_code + "\n"

    return output

def generate_things(csv_file):
    """Generate code to instantiate the things for npcs or rooms"""
    things = {}

    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            amount = int(row['amount'])
            thing_name = row['name']
            description = row['description']
            owner = row['owner']
            weight = float(row['weight'])
            size = row['size']
            applicable = bool(row['applicable'])
            target = row['target'].split(" ")
            if len(target) == 1 and target[0] == '':
                target = None
            color = row['color']
            article = row['article']
            prep = row['preposition']
            thing = Thing(thing_name, description, amount, weight, size, applicable, target, color, article, prep)
            things[owner] = thing
    
    return things


def generate_npcs(csv_file):
    """Generate code to instantiate the things for npcs or rooms"""
    npcs = {}

    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            npc_name = row['name']
            description = row['description']
            room = row['room']
            article = row['article']
            response = row['response']
            npc = NPC(npc_name, description, article, response)
            slug = npc.slugify()
            if slug in npcs:
                logger.error(f"Duplicate NPC slug: {slug}")
            npcs[room] = npc
    
    return npcs

def generate_npc_code(npcs, rooms, room_lookup):
    output = ""
    for room_name, npc in npcs.items():
        if room_name not in room_lookup:
            if room_name not in rooms:
                logger.error(f"No room found for {npc=} - {room_name=}")
                logger.debug(" ".join(sorted(list(room_lookup.keys()))))
                logger.debug(" ".join(sorted(rooms)))
                break
            else:
                room = rooms[room_name]
        else:
            room = room_lookup[room_name]
        output += f"\n{npc.slugify()} = NPC('{npc.name}', '{npc.description}', '{npc.article}', '{npc.response}')\n"
        output += f"{room.slugify()}.add_npc({npc.slugify()})\n"

    return output

def generate_thing_code(things, rooms, room_lookup, npcs):

    output = ""

    npcs_by_slug = {npc.slugify(): npc for npc in npcs.values()}

    for owner, thing in things.items():
        if thing.targets == None:
            application_targets = "[]"
        else:
            application_targets = '["'+ '", "'.join(thing.targets) +'"]'

        if thing.size == 'SMALL':
            size = Size.SMALL
        elif thing.size == 'MEDIUM':
            size = Size.MEDIUM
        else:
            size = Size.LARGE

        thing_code = f"{thing.slugify()} = Thing('{thing.name}', '{thing.description}', {thing.amount}, {thing.weight}, {size}, {thing.applicable}, {application_targets}, '{thing.color}', '{thing.article}', '{thing.prep}')"
        
        if owner in rooms:
            owner_object = rooms[owner]
        elif owner in room_lookup:
            owner_object = rooms[room_lookup[owner]]
        elif owner in npcs_by_slug:
            owner_object = npcs_by_slug[owner]
        else:
            logger.error(f"Unknown owner: {owner} for {thing=}") 
            continue
        thing_code += f"\n{owner_object.slugify()}.add_object({thing.slugify()})"
        output += f"{thing_code}\n"

    return output

@click.group
@click.option("--output", "-o", type=click.Path(exists=False, file_okay=True, dir_okay=False, writable=True), default="output.py", help="Output file path")
@click.pass_context
def cli(ctx, output):
    ctx.ensure_object(dict)
    ctx.obj["output"] = output

@cli.command()
@click.argument('csv_type', type=click.Choice(['rooms', 'npcs', 'things']))
@click.argument('csv_rooms')
@click.option('--csv_npcs', '--npcs')
@click.option('--csv_things', '--things')
@click.option('--list-objects', '-l', is_flag=True, default=False, help="List all objects")
@click.option('--generate-all', '--all', '-a', is_flag=True, default=False, help="Generate all objects")
@click.pass_context
def generate(ctx, csv_type, csv_rooms, csv_npcs, csv_things, list_objects, generate_all):
    logger.info(f"Generating code for {csv_type}")
    logger.info(f"{ctx.obj}")
    output = ""

    rooms, room_lookup = generate_rooms(csv_rooms)
    if list_objects:
        print(rooms.keys())

    if csv_type == "rooms" or generate_all:
        room_code = generate_room_code(rooms)
        path_code = generate_path_code(csv_rooms, rooms, room_lookup)
        # Combine the two blocks of code
        output = room_code
        output += "\n" + path_code + "\n"
    if csv_type == "npcs" or generate_all:
        npcs = generate_npcs(csv_npcs)
        if list_objects:
            print(npcs.keys())
        output += generate_npc_code(npcs, rooms, room_lookup)
    if csv_type == "things" or generate_all:
        npcs = generate_npcs(csv_npcs)
        print(f"NPCS: {npcs.keys()}")
        things = generate_things(csv_things)
        if list_objects:
            print(things.keys())
        output += generate_thing_code(things, rooms, room_lookup, npcs)

    if not list_objects:
        with open(ctx.obj["output"], 'w') as f:
            f.write(output)



if __name__ == "__main__":
    cli()
    #csv_file = 'rooms_and_paths.csv'  # Replace with your CSV file name
    #output = generate_code(csv_file)
    #print(output)