from shift.universe import Universe
from shift.room import Room, Path, Direction
from shift.quests import Quest, QuestCondition, QuestConditionPlayerHasThing, QuestConditionPlayerEnteredRoom, QuestReward, CutScene
from shift.things import Thing, Size
from shift.npcs import NPC
from shift.maps import Map
from shift.screen import Screen


def test() -> Universe:
    """Test the game."""
    logger.debug("Testing game")

    universe = prepare_universe()
    universe.print_paths()
    universe.present_room()    

    #universe.print_position()

    universe.move_player(subway_alex_entryhall)
    universe.move_player(subway_alex_platform)
    universe.move_player(subway_train_u8)
    universe.move_player(subway_jwb_platform)
    universe.move_player(subway_jwb_maintenance)
    universe.move_player(subway_jwb_entryhall)
    universe.move_player(park_entry)
    universe.move_player(park_lake)
    universe.move_player(park_entry)
    universe.move_player(subway_jwb_entryhall)
    universe.move_player(subway_jwb_platform)
    universe.move_player(subway_train_u8)
    universe.move_player(subway_alex_platform)
    universe.move_player(subway_train_u8)
    universe.move_player(subway_jwb_platform)
    universe.move_player(subway_jwb_entryhall)
    universe.move_player(subway_jwb_maintenance)
    universe.move_player(subway_jwb_entryhall)

    return universe


def prepare_universe() -> Universe:
    """
    Prepare an example universe for testing.
    """
    u = universe = Universe("Test Universe", "A testing sandbox")

    alexanderplatz = Room("Alexanderplatz", "The heart of the city", "Alex")
    u.add_room(alexanderplatz)

    park_lake = Room("Lake", "The largest lake in the park", "Park")
    park_bench = Room("Bench", "A bench by the lake", "Park")
    park_entry = Room("Park Entry", "An open metal gateway forms the entrance to the park", "Park")

    bum = NPC("Bum", "A very filthy and smelly homeless person", response="Got a euro?")
    park_lake.add_npc(bum)

    path_lake_bench = Path("Gravel Path", "A tidy gravel path between lake and bench", park_lake, park_bench)
    path_parkentry_lake = Path("Walkway", "A path in the park", park_entry, park_lake)
    path_parkentry_bench = Path("Walkway", "A path in the park", park_entry, park_bench)

    u.add_paths([path_lake_bench, path_parkentry_lake, path_parkentry_bench])
    u.add_rooms([park_lake, park_bench, park_entry])

    subway_train_u8 = Room("U8 Train", "The U8 train in the subway", "Subway", prep="in the")
    u.add_room(subway_train_u8)

    subway_jwb_entryhall = Room("Entry Hallway", "The entry hall with various tunnels leading to the subway.", "Jannowitzbrücke")
    subway_jwb_platform = Room("Platform", "The platform in the subway", "Jannowitzbrücke")
    subway_jwb_maintenance = Maintenance("Maintenance Room", "The maintenance room at Jannowitzbrücke. It smells like somebody pissed into a corner.", "Jannowitzbrücke", prep="in")
    subway_jwb_entryhall.seen_objects.append(subway_jwb_maintenance.maintenance_door)
    subway_jwb_entryhall.objects.append(subway_jwb_maintenance.maintenance_door)


    path_subway_jwb_stairs = Path("Stairs", "Stairs connecting the park and subway", park_entry, subway_jwb_entryhall, verb="use")
    path_subway_jwb_maint = Path("Maintenance Door", "An access door leading into the maintenance room", subway_jwb_entryhall, subway_jwb_maintenance, verb="pass through")
    path_subway_jwb_platform = Path("Stairs", "Stairs connecting the entryhall and platform", subway_jwb_entryhall, subway_jwb_platform)
    path_subway_jwb_train = Path("U8 Train Door", "A door leading into the U8 train", subway_jwb_platform, subway_train_u8, verb="pass through", prep="into", prefix="You wait for the train to arrive.")

    u.add_rooms([subway_jwb_entryhall, subway_jwb_maintenance, subway_jwb_platform])
    u.add_paths([path_subway_jwb_stairs, path_subway_jwb_maint, path_subway_jwb_platform, path_subway_jwb_train])

    subway_alex_entryhall = Room("Entry Hall", "The entry hall of the U8 station at Alexanderplatz", "Alexanderplatz")
    subway_alex_platform = Room("Platform", "The U8 train platform at Alexanderplatz", "Alexanderplatz")
    subway_alex_maintenance = Room("Maintenance Room", "The maintenance room of the U8 station at Alexanderplatz", "Alexanderplatz")

    path_alex_subway_escalator = Path("Escalator", "An escalator leading to the platform", subway_alex_entryhall, subway_alex_platform, verb="use")
    path_alex_stairs = Path("Staircase", "A staircase leading up to the Alexanderplatz", subway_alex_entryhall, alexanderplatz)
    path_subway_alex_train = Path("U8 Train Door", "A door leading into the U8 train at Alexanderplatz", subway_alex_platform, subway_train_u8, verb="pass through", prep="into", prefix="You wait for the train to arrive.")

    u.add_paths([path_alex_subway_escalator, path_alex_stairs, path_subway_alex_train])
    u.add_rooms([subway_alex_entryhall, subway_alex_platform, subway_alex_maintenance])

    class MaintenanceKeyQuestCondition(QuestCondition):
        def check(self, player: Player) -> bool:
            completed = player.has_item("Maintenance Key")
            if completed:
                self.mark_as_complete()
                return True
            else:
                return False

    test_quest = Quest(
        name="Maintenance Key",
        description=f"Get the maintenance key.",
        conditions=[MaintenanceKeyQuestCondition("Aquire Key", "You need to find the Maintenance key")],
        rewards=[ItemLoss("Maintenance Key")]
    )

    bvg_technician = NPC("BVG Technician", "A subway technician. He looks annoyed by something.", response="Sorry, i'm busy. I lost my key and need to find it.")
    bvg_technician.add_quest(test_quest)
    subway_jwb_entryhall.add_npc(bvg_technician)


    universe.start = alexanderplatz
    universe.reset()

    return universe


def c_game() -> Universe:
    """Create the c-game universe."""

    universe = Universe("c-adventure", "A c-base adventure game")

    rs20_backyard_outside = Room(name="RS20 Backyard", description="A cozy second backyard at Rungestraße 20", location="outside")
    schleuse_c_base = Room(name="Schleuse", description="An entry into c-base", location="c-base")
    mainhall_c_base = Room(name="Mainhall", description="A large room with tables, a huge projection screen and a bar", location="c-base")
    seminarroom_c_base = Room(name="Seminarroom", description="A meeting room for seminars", location="c-base")
    weltenbaulab_c_base_member_area = Room(name="Weltenbaulab", description="The world construction laboratory", location="c-base member area")
    c_lab_c_base_member_area = Room(name="c-lab", description="An electronics lab", location="c-base member area")
    soundlab_c_base_member_area = Room(name="soundlab", description="A professional studio", location="c-base member area")
    nerdarea_c_base_member_area = Room(name="Nerdarea", description="The member's only area", location="c-base member area")
    werkstatt_c_base_member_area = Room(name="Werkstatt", description="The woodworking workshop", location="c-base member area")
    robolab_c_base_member_area = Room(name="Robolab", description="A very dark but strangely colourful room", location="c-base member area")
    bridge_c_base_member_area = Room(name="Bridge", description="You can't go in there, or can you?", location="c-base member area")
    aboretum_outside = Room(name="Aboretum", description="Some benches and tables as well as a BBQ and a large Umbrella are set up here.", location="outside")
    he1_c_base = Room(name="HE1", description="Hochebene 1", location="c-base")
    he2_c_base = Room(name="HE2", description="Hochebene 2", location="c-base")
    toilet__wheelchair__c_base = Room(name="Toilet (Wheelchair)", description="A cubic room containing wheelchair accessible potty and basin", location="c-base")
    toilet__mens__c_base = Room(name="Toilet (Mens)", description="A quite dark but interestingly illuminated room with three stalls, three urinals and two wash basins", location="c-base")
    toilet__womens__c_base = Room(name="Toilet (Womens)", description="A rather bright but boringly illuminated room with three stalls and two wash basins", location="c-base")
    toilet__memberarea__c_base_member_area = Room(name="Toilet (Memberarea)", description="", location="c-base member area")
    mondrian_room_c_base_member_area = Room(name="Mondrian room", description="A very Piet Mondrian looking fully tiled room with a shower", location="c-base member area")
    bar_c_base = Room(name="Bar", description="In the center of the mainhall, there's a rather big and fancy bar with lots of illumination and 4 huge fridges.", location="c-base")
    combu_se_c_base = Room(name="Combu:se", description="Behind the swinging door is c-base's tea kitchen.", location="c-base")
    hardwarelager_c_base_member_area = Room(name="Hardwarelager", description="A room chock full of vintage and not so vintage hardware. Occasionally your hear a compressor whirr up.", location="c-base member area")
    jannowitzbrücke_outside = Room(name="Jannowitzbrücke", description="A rather nondescript bridge over the channeled river spree. On the northern side is the Trainstation Jannwoitzbrücke, on the southern side you see the chinese embassy and a riverside walkway to the c-base.", location="outside")
    trainstation_jannowitzbrücke_outside = Room(name="Trainstation Jannowitzbrücke", description="Part of the east west railway through Berlin, this station offers access to the U8,S3,S5,S7 and S9. Other trains just pass through.", location="outside")
    u_bahn_platform_trainstation_jannowitzbrücke = Room(name="U-Bahn Platform", description="A not so busy train platform only serving the U8 U-Bahn", location="trainstation jannowitzbrücke")
    s_bahn_platform_trainstation_jannowitzbrücke = Room(name="S-Bahn Platform", description="An elevated S-Bahn stop looking over the Spree, you can even see c-base's arboretum from up here. To the other side is a large construction with a lot of ducks. This station serves the S3, S5, S7 and S9.", location="trainstation jannowitzbrücke")
    s_bahn_s3_s_bahn = Room(name="S-Bahn S3", description="The S3 train", location="s-bahn")
    s_bahn_platform_trainstation_alex = Room(name="S-Bahn Platform", description="A quite busy train platform right beneath the c-base antenna.", location="trainstation alex")
    central_hall_trainstation_alex = Room(name="Central Hall", description="A long and bustling hallway below the S-Bahn. It sports several fast food and convenience stores and other commercial stuff. You can buy tickets here.", location="trainstation alex")

    universe.add_rooms([rs20_backyard_outside, schleuse_c_base, mainhall_c_base, seminarroom_c_base, weltenbaulab_c_base_member_area, c_lab_c_base_member_area, soundlab_c_base_member_area, nerdarea_c_base_member_area, werkstatt_c_base_member_area, robolab_c_base_member_area, bridge_c_base_member_area, aboretum_outside, he1_c_base, he2_c_base, toilet__wheelchair__c_base, toilet__mens__c_base, toilet__womens__c_base, toilet__memberarea__c_base_member_area, mondrian_room_c_base_member_area, bar_c_base, combu_se_c_base, hardwarelager_c_base_member_area, jannowitzbrücke_outside, trainstation_jannowitzbrücke_outside, u_bahn_platform_trainstation_jannowitzbrücke, s_bahn_platform_trainstation_jannowitzbrücke, s_bahn_s3_s_bahn, s_bahn_platform_trainstation_alex, central_hall_trainstation_alex])

    outside_entrydoor = Path(name="entrydoor", description="A cozy second backyard at Rungestraße 20", start=schleuse_c_base, end=rs20_backyard_outside)
    c_base_entrydoor = Path(name="entrydoor", description="An entry into c-base", start=rs20_backyard_outside, end=schleuse_c_base)
    c_base_walkway = Path(name="walkway", description="A large room with tables, a huge projection screen and a bar", start=schleuse_c_base, end=mainhall_c_base)
    c_base_seminarroom_door = Path(name="seminarroom door", description="A meeting room for seminars", start=mainhall_c_base, end=seminarroom_c_base)
    c_base_member_area_stairs = Path(name="stairs", description="The world construction laboratory", start=mainhall_c_base, end=weltenbaulab_c_base_member_area)
    c_base_member_area_c_lab_door = Path(name="c-lab door", description="An electronics lab", start=weltenbaulab_c_base_member_area, end=c_lab_c_base_member_area)
    c_base_member_area_soundlab_door = Path(name="soundlab door", description="A professional studio", start=weltenbaulab_c_base_member_area, end=soundlab_c_base_member_area)
    c_base_member_area_nerdarea_door = Path(name="nerdarea door", description="The member's only area", start=weltenbaulab_c_base_member_area, end=nerdarea_c_base_member_area)
    c_base_member_area_workshop_door = Path(name="workshop door", description="The woodworking workshop", start=nerdarea_c_base_member_area, end=werkstatt_c_base_member_area)
    c_base_member_area_robolab_door = Path(name="robolab door", description="A very dark but strangely colourful room", start=nerdarea_c_base_member_area, end=robolab_c_base_member_area)
    c_base_member_area_bridge_door = Path(name="bridge door", description="You can't go in there, or can you?", start=nerdarea_c_base_member_area, end=bridge_c_base_member_area)
    outside_large_mainhall_doors = Path(name="large mainhall doors", description="Some benches and tables as well as a BBQ and a large Umbrella are set up here.", start=mainhall_c_base, end=aboretum_outside)
    outside_basement_door = Path(name="basement door", description="Some benches and tables as well as a BBQ and a large Umbrella are set up here.", start=nerdarea_c_base_member_area, end=aboretum_outside)
    outside_walkway = Path(name="walkway", description="Some benches and tables as well as a BBQ and a large Umbrella are set up here.", start=rs20_backyard_outside, end=aboretum_outside)
    c_base_ladder = Path(name="ladder", description="Hochebene 2", start=mainhall_c_base, end=he2_c_base)
    c_base_wheelchair_accessible_door = Path(name="wheelchair accessible door", description="A cubic room containing wheelchair accessible potty and basin", start=mainhall_c_base, end=toilet__wheelchair__c_base)
    c_base_mens_toilet_door = Path(name="Mens toilet door", description="A quite dark but interestingly illuminated room with three stalls, three urinals and two wash basins", start=mainhall_c_base, end=toilet__mens__c_base)
    c_base_womens_toilet_door = Path(name="Womens toilet door", description="A rather bright but boringly illuminated room with three stalls and two wash basins", start=mainhall_c_base, end=toilet__womens__c_base)
    c_base_member_area_members_toilet_door = Path(name="Members toilet door", description="", start=weltenbaulab_c_base_member_area, end=toilet__memberarea__c_base_member_area)
    c_base_member_area_mondrian_door = Path(name="Mondrian door", description="A very Piet Mondrian looking fully tiled room with a shower", start=toilet__memberarea__c_base_member_area, end=mondrian_room_c_base_member_area)
    c_base_entryway = Path(name="entryway", description="In the center of the mainhall, there's a rather big and fancy bar with lots of illumination and 4 huge fridges.", start=mainhall_c_base, end=bar_c_base)
    c_base_swinging_door = Path(name="swinging door", description="Behind the swinging door is c-base's tea kitchen.", start=bar_c_base, end=combu_se_c_base)
    c_base_member_area_door_with_a_grill = Path(name="door with a grill", description="A room chock full of vintage and not so vintage hardware. Occasionally your hear a compressor whirr up.", start=weltenbaulab_c_base_member_area, end=hardwarelager_c_base_member_area)
    outside_riverside_walkway = Path(name="Riverside walkway", description="A rather nondescript bridge over the channeled river spree. On the northern side is the Trainstation Jannwoitzbrücke, on the southern side you see the chinese embassy and a riverside walkway to the c-base.", start=aboretum_outside, end=jannowitzbrücke_outside)
    outside_entry = Path(name="Entry", description="A rather nondescript bridge over the channeled river spree. On the northern side is the Trainstation Jannwoitzbrücke, on the southern side you see the chinese embassy and a riverside walkway to the c-base.", start=trainstation_jannowitzbrücke_outside, end=jannowitzbrücke_outside)
    outside_stairs_down = Path(name="stairs down", description="Part of the east west railway through Berlin, this station offers access to the U8,S3,S5,S7 and S9. Other trains just pass through.", start=u_bahn_platform_trainstation_jannowitzbrücke, end=trainstation_jannowitzbrücke_outside)
    outside_stairs_up = Path(name="stairs up", description="Part of the east west railway through Berlin, this station offers access to the U8,S3,S5,S7 and S9. Other trains just pass through.", start=s_bahn_platform_trainstation_alex, end=trainstation_jannowitzbrücke_outside)
    trainstation_jannowitzbrücke_elevator = Path(name="elevator", description="A not so busy train platform only serving the U8 U-Bahn", start=s_bahn_platform_trainstation_alex, end=u_bahn_platform_trainstation_jannowitzbrücke)
    trainstation_jannowitzbrücke_train_door = Path(name="train door", description="An elevated S-Bahn stop looking over the Spree, you can even see c-base's arboretum from up here. To the other side is a large construction with a lot of ducks. This station serves the S3, S5, S7 and S9.", start=s_bahn_s3_s_bahn, end=s_bahn_platform_trainstation_alex)
    s_bahn_train_door = Path(name="train door", description="The S3 train", start=s_bahn_platform_trainstation_alex, end=s_bahn_s3_s_bahn)
    trainstation_alex_train_door = Path(name="train door", description="A quite busy train platform right beneath the c-base antenna.", start=s_bahn_s3_s_bahn, end=s_bahn_platform_trainstation_alex)
    trainstation_alex_escalator = Path(name="escalator", description="A long and bustling hallway below the S-Bahn. It sports several fast food and convenience stores and other commercial stuff. You can buy tickets here.", start=s_bahn_platform_trainstation_alex, end=central_hall_trainstation_alex)

    universe.add_paths([outside_entrydoor, c_base_entrydoor, c_base_walkway, c_base_seminarroom_door, c_base_member_area_stairs, c_base_member_area_c_lab_door, c_base_member_area_soundlab_door, c_base_member_area_nerdarea_door, c_base_member_area_workshop_door, c_base_member_area_robolab_door, c_base_member_area_bridge_door, outside_large_mainhall_doors, outside_basement_door, outside_walkway, c_base_ladder, c_base_wheelchair_accessible_door, c_base_mens_toilet_door, c_base_womens_toilet_door, c_base_member_area_members_toilet_door, c_base_member_area_mondrian_door, c_base_entryway, c_base_swinging_door, c_base_member_area_door_with_a_grill, outside_riverside_walkway, outside_entry, outside_stairs_down, outside_stairs_up, trainstation_jannowitzbrücke_elevator, trainstation_jannowitzbrücke_train_door, s_bahn_train_door, trainstation_alex_train_door, trainstation_alex_escalator])
    
    test_key = Thing("Bar Key", "The missing key")
    combu_se_c_base.add_object(test_key)

    test_quest_condition = QuestConditionPlayerHasThing("Get key", "You got the key", test_key)
    test_quest = Quest("Fetch key", "Search and return the missing key")
    test_quest.add_condition(test_quest_condition)

    barbot = NPC('Barbot', 'A standard issue bar bot', 'the', '')
    barbot.add_quest(test_quest)
    bar_c_base.add_npc(barbot)

    bum = NPC('Bum', 'A haggard looking middle aged guy, obviously homeless', 'a', 'Go away!')
    aboretum_outside.add_npc(bum)
    club_mate = Thing('Club Mate', 'A nice cold club mate', 10, 0.8, Size.SMALL, True, ["player", "fridge"], 'Golden', '', '')
    barbot.add_object(club_mate)
    fridge = Thing('Fridge', 'A big fridge with lots of beverages inside', 1, 250.0, Size.LARGE, True, [], 'Gray', '', '')
    bar_c_base.add_object(fridge)
    doorbell = Thing('Doorbell', 'A computermouse that seems to have been repurposed as doorbell.', 1, 0.0, Size.SMALL, True, [], 'Gray', '', '')
    rs20_backyard_outside.add_object(doorbell)
    large_umbrella = Thing('Large Umbrella', 'A big umbrella covering the seating area', 1, 80.0, Size.LARGE, True, [], 'Green', '', '')
    aboretum_outside.add_object(large_umbrella)

    test_cutscene = CutScene("Met the Symbiont", "You notice a strange lifeform living near the toilets. It glows green-ish and seems to talk to you.. telepathically..?!", dialog=True)
    test_cutscene_condition = QuestConditionPlayerEnteredRoom("Symbiont", "Entered the men's toilet", toilet__mens__c_base)
    test_cutscene.add_condition(test_cutscene_condition)
    universe.add_cutscene(test_cutscene)

    outside_map = Map("outside", "The map of the outside area.")
    universe.add_map(outside_map)

    universe.start = rs20_backyard_outside
    universe.reset()
    universe.render_graphs()

    logo_screen = Screen("logo_screen", "The intro screen.")
    logo_screen.display_image()

    return universe


def foobar():
    outside_rs20_backyard = Room(name="RS20 Backyard", description="A cozy second backyard at Rungestraße 20", location="outside")
    c_base_schleuse = Room(name="Schleuse", description="An entry into c-base", location="c-base")
    c_base_mainhall = Room(name="Mainhall", description="A large room with tables, a huge projection screen and a bar", location="c-base")
    c_base_seminarroom = Room(name="Seminarroom", description="A meeting room for seminars", location="c-base")
    c_base_member_area_weltenbaulab = Room(name="Weltenbaulab", description="The world construction laboratory", location="c-base member area")
    c_base_member_area_c_lab = Room(name="c-lab", description="An electronics lab", location="c-base member area")
    c_base_member_area_soundlab = Room(name="soundlab", description="A professional studio", location="c-base member area")
    c_base_member_area_nerdarea = Room(name="Nerdarea", description="The member's only area", location="c-base member area")
    c_base_member_area_werkstatt = Room(name="Werkstatt", description="The woodworking workshop", location="c-base member area")
    c_base_member_area_robolab = Room(name="Robolab", description="A very dark but strangely colourful room", location="c-base member area")
    c_base_member_area_bridge = Room(name="Bridge", description="You can't go in there, or can you?", location="c-base member area")
    outside_aboretum = Room(name="Aboretum", description="Some benches and tables as well as a BBQ and a large Umbrella are set up here.", location="outside")
    c_base_he1 = Room(name="HE1", description="Hochebene 1", location="c-base")
    c_base_he2 = Room(name="HE2", description="Hochebene 2", location="c-base")
    c_base_toilet_wheelchair = Room(name="Toilet (Wheelchair)", description="A cubic room containing wheelchair accessible potty and basin", location="c-base")
    c_base_toilet_mens = Room(name="Toilet (Mens)", description="A quite dark but interestingly illuminated room with three stalls, three urinals and two wash basins", location="c-base")
    c_base_toilet_womens = Room(name="Toilet (Womens)", description="A rather bright but boringly illuminated room with three stalls and two wash basins", location="c-base")
    c_base_member_area_toilet_memberarea = Room(name="Toilet (Memberarea)", description="", location="c-base member area")
    c_base_member_area_mondrian_room = Room(name="Mondrian room", description="A very Piet Mondrian looking fully tiled room with a shower", location="c-base member area")
    c_base_bar = Room(name="Bar", description="In the center of the mainhall, there's a rather big and fancy bar with lots of illumination and 4 huge fridges.", location="c-base")
    c_base_combuse = Room(name="Combu:se", description="Behind the swinging door is c-base's tea kitchen.", location="c-base")
    test_key = Thing("Bar Key", "The missing key")
    c_base_combuse.add_object(test_key)
    universe.add_rooms([outside_rs20_backyard, c_base_schleuse, c_base_mainhall, c_base_seminarroom, c_base_member_area_weltenbaulab, c_base_member_area_c_lab, c_base_member_area_soundlab, c_base_member_area_nerdarea, c_base_member_area_werkstatt, c_base_member_area_robolab, c_base_member_area_bridge, outside_aboretum, c_base_he1, c_base_he2, c_base_toilet_wheelchair, c_base_toilet_mens, c_base_toilet_womens, c_base_member_area_toilet_memberarea, c_base_member_area_mondrian_room, c_base_bar, c_base_combuse])

    outside_entrydoor = Path(name="entrydoor", description="A cozy second backyard at Rungestraße 20", start=c_base_schleuse, end=outside_rs20_backyard)
    c_base_entrydoor = Path(name="entrydoor", description="An entry into c-base", start=outside_rs20_backyard, end=c_base_schleuse)
    c_base_walkway = Path(name="walkway", description="A large room with tables, a huge projection screen and a bar", start=c_base_schleuse, end=c_base_mainhall)
    c_base_seminarroom_door = Path(name="seminarroom door", description="A meeting room for seminars", start=c_base_mainhall, end=c_base_seminarroom)
    c_base_member_area_stairs = Path(name="stairs", description="The world construction laboratory", start=c_base_mainhall, end=c_base_member_area_weltenbaulab)
    c_base_member_area_c_lab_door = Path(name="c-lab door", description="An electronics lab", start=c_base_member_area_weltenbaulab, end=c_base_member_area_c_lab)
    c_base_member_area_soundlab_door = Path(name="soundlab door", description="A professional studio", start=c_base_member_area_weltenbaulab, end=c_base_member_area_soundlab)
    c_base_member_area_nerdarea_door = Path(name="nerdarea door", description="The member's only area", start=c_base_member_area_weltenbaulab, end=c_base_member_area_nerdarea)
    c_base_member_area_workshop_door = Path(name="workshop door", description="The woodworking workshop", start=c_base_member_area_nerdarea, end=c_base_member_area_werkstatt)
    c_base_member_area_robolab_door = Path(name="robolab door", description="A very dark but strangely colourful room", start=c_base_member_area_nerdarea, end=c_base_member_area_robolab)
    c_base_member_area_bridge_door = Path(name="bridge door", description="You can't go in there, or can you?", start=c_base_member_area_nerdarea, end=c_base_member_area_bridge)
    outside_large_mainhall_doors = Path(name="large mainhall doors", description="Some benches and tables as well as a BBQ and a large Umbrella are set up here.", start=c_base_mainhall, end=outside_aboretum)
    outside_basement_door = Path(name="basement door", description="Some benches and tables as well as a BBQ and a large Umbrella are set up here.", start=c_base_member_area_nerdarea, end=outside_aboretum)
    outside_walkway = Path(name="walkway", description="Some benches and tables as well as a BBQ and a large Umbrella are set up here.", start=outside_rs20_backyard, end=outside_aboretum)
    c_base_ladder = Path(name="ladder", description="Hochebene 2", start=c_base_mainhall, end=c_base_he2)
    c_base_wheelchair_accessible_door = Path(name="wheelchair accessible door", description="A cubic room containing wheelchair accessible potty and basin", start=c_base_mainhall, end=c_base_toilet_wheelchair)
    c_base_mens_toilet_door = Path(name="Mens toilet door", description="A quite dark but interestingly illuminated room with three stalls, three urinals and two wash basins", start=c_base_mainhall, end=c_base_toilet_mens)
    c_base_womens_toilet_door = Path(name="Womens toilet door", description="A rather bright but boringly illuminated room with three stalls and two wash basins", start=c_base_mainhall, end=c_base_toilet_womens)
    c_base_member_area_members_toilet_door = Path(name="Members toilet door", description="", start=c_base_member_area_weltenbaulab, end=c_base_member_area_toilet_memberarea)
    c_base_member_area_mondrian_door = Path(name="Mondrian door", description="A very Piet Mondrian looking fully tiled room with a shower", start=c_base_member_area_toilet_memberarea, end=c_base_member_area_mondrian_room)
    c_base_entryway = Path(name="entryway", description="In the center of the mainhall, there's a rather big and fancy bar with lots of illumination and 4 huge fridges.", start=c_base_mainhall, end=c_base_bar)
    c_base_swinging_door = Path(name="swinging door", description="Behind the swinging door is c-base's tea kitchen.", start=c_base_bar, end=c_base_combuse)
    universe.add_paths([outside_entrydoor, c_base_entrydoor, c_base_walkway, c_base_seminarroom_door, c_base_member_area_stairs, c_base_member_area_c_lab_door, c_base_member_area_soundlab_door, c_base_member_area_nerdarea_door, c_base_member_area_workshop_door, c_base_member_area_robolab_door, c_base_member_area_bridge_door, outside_large_mainhall_doors, outside_basement_door, outside_walkway, c_base_ladder, c_base_wheelchair_accessible_door, c_base_mens_toilet_door, c_base_womens_toilet_door, c_base_member_area_members_toilet_door, c_base_member_area_mondrian_door, c_base_entryway, c_base_swinging_door])

    test_quest_condition = QuestConditionPlayerHasThing("Get key", "You got the key", test_key)
    test_quest = Quest("Fetch key", "Search and return the missing key")
    test_quest.add_condition(test_quest_condition)

    merchant = NPC('Barbot', 'A carbon unit trying to sell drinks to everyone')
    mate = Thing("Mate", "An exquisite refreshing beverage that has a slightly acquired taste.")
    beer = Thing("Beer", "A nice bottle of czech beer.")
    
    merchant.add_object(mate)
    merchant.add_object(beer)
    merchant.add_quest(test_quest)
    c_base_bar.add_npc(merchant)

    test_cutscene = CutScene("Met the Symbiont", "You notice a strange lifeform living near the toilets. It glows green-ish and seems to talk to you.. telepathically..?!", dialog=True)
    test_cutscene_condition = QuestConditionPlayerEnteredRoom("Symbiont", "Entered the men's toilet", c_base_toilet_mens)
    test_cutscene.add_condition(test_cutscene_condition)
    universe.add_cutscene(test_cutscene)

    universe.start = outside_rs20_backyard
    universe.reset()
    universe.render_graphs()
    return universe
