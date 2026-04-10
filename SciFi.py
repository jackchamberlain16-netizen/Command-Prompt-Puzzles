import textwrap

class Item:
    def __init__(self, name, description, takable=True):
        self.name = name
        self.description = description
        self.takable = takable

class Room:
    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.exits = {}         
        self.items = {}         
        self.locked_exits = {}  

    def add_exit(self, direction, room, locked_by=None):
        self.exits[direction] = room
        if locked_by:
            self.locked_exits[direction] = locked_by

    def add_item(self, item):
        self.items[item.name.lower()] = item

class Player:
    def __init__(self, starting_room):
        self.current_room = starting_room
        self.inventory = {}

    def has_item(self, item_name):
        return item_name.lower() in self.inventory

class SpaceStationGame:
    def __init__(self):
        self.rooms = {} 
        self.playing = True
        
        # --- Sci-Fi Puzzle State Trackers ---
        self.gas_cleared = False
        self.bot_bypassed = False
        self.power_restored = False
        
        self.setup_world()

    def setup_world(self):
        """Builds the Sci-Fi game world."""
        # --- 1. Create Rooms ---
        airlock = Room("Airlock", "A cold, metallic airlock. The exterior doors are sealed shut. A dark corridor lies to the east.")
        corridor = Room("Main Corridor", "Flickering neon lights illuminate a long metal hallway. Doors lead north, south, east, and west.")
        quarters = Room("Crew Quarters", "Messy bunks line the walls. It looks like the crew left in a hurry.")
        cargo_bay = Room("Cargo Bay", "A massive storage area. A ruptured pipe is spewing thick, green toxic gas into the air! You can barely see.")
        mess_hall = Room("Mess Hall", "Overturned tables and scattered food trays. A massive, rusted Security Bot blocks the east door, sparking violently.")
        medbay = Room("Medbay", "A pristine, white medical facility. The smell of antiseptics is strong here.")
        engineering = Room("Engineering", "The heart of the station. A massive power generator sits offline. There is an empty fuse panel on the wall.")
        escape_pod = Room("Escape Pod", "A small, cramped pod with a single chair and a launch button.")

        self.rooms["engineering"] = engineering
        self.rooms["escape_pod"] = escape_pod

        # --- 2. Create Items ---
        wrench = Item("Heavy Wrench", "A solid steel hydro-wrench. Perfect for tightening pipes.")
        id_card = Item("ID Card", "A plastic security keycard belonging to the Chief Medical Officer.")
        data_pad = Item("Data Pad", "A digital tablet. You might be able to 'read pad' to see its logs.")
        coolant = Item("Liquid Coolant", "A flask of industrial-grade synthetic coolant. It is freezing cold.")
        fuses = Item("Power Fuses", "A set of high-capacity plasma fuses.")

        self.special_items = {
            "fuses": fuses
        }

        # --- 3. Place Items ---
        airlock.add_item(wrench)
        quarters.add_item(id_card)
        quarters.add_item(data_pad)
        medbay.add_item(coolant)
        # Fuses start in the cargo bay, but are hidden by the gas!
        cargo_bay.add_item(fuses)

        # --- 4. Connect Rooms ---
        airlock.add_exit("east", corridor)
        
        corridor.add_exit("west", airlock)
        corridor.add_exit("north", quarters)
        corridor.add_exit("south", cargo_bay)
        corridor.add_exit("east", mess_hall)
        
        quarters.add_exit("south", corridor)
        cargo_bay.add_exit("north", corridor)
        
        mess_hall.add_exit("west", corridor)
        mess_hall.add_exit("south", medbay, locked_by="id card") 
        # Engineering is locked behind the Bot puzzle, not a key!
        
        medbay.add_exit("north", mess_hall)
        engineering.add_exit("west", mess_hall)
        engineering.add_exit("north", escape_pod)

        self.player = Player(starting_room=airlock)

    def display_text(self, text):
        print(textwrap.fill(text, width=70))

    def announce_room(self):
        room = self.player.current_room
        print(f"\n=== {room.name.upper()} ===")
        
        desc = room.description
        if room.name == "Cargo Bay" and self.gas_cleared:
            desc = desc.replace("A ruptured pipe is spewing thick, green toxic gas into the air! You can barely see.", "The air is clear. The ruptured pipe has been tightly sealed.")
        if room.name == "Mess Hall" and self.bot_bypassed:
            desc = desc.replace("A massive, rusted Security Bot blocks the east door, sparking violently.", "The Security Bot sits peacefully in the corner, its gears running smoothly.")
        if room.name == "Engineering" and self.power_restored:
            desc = desc.replace("A massive power generator sits offline. There is an empty fuse panel on the wall.", "The generator hums with intense energy! The station has power.")
            
        self.display_text(desc)

    def look(self):
        self.announce_room()
        room = self.player.current_room
        
        # Environmental Hazard Logic: Hide items if gas is active
        if room.name == "Cargo Bay" and not self.gas_cleared:
            print("\nThe gas is too thick. You can't make out any items in here.")
        elif room.items:
            item_names = [item.name for item in room.items.values()]
            print(f"\nYou notice: {', '.join(item_names)}")

        exits = ", ".join(self.player.current_room.exits.keys())
        if exits:
            print(f"Obvious Exits: {exits}")
        else:
            print("There are no obvious exits.")

    def move(self, direction):
        room = self.player.current_room
        
        # Bot blocks the east exit in the Mess Hall
        if room.name == "Mess Hall" and direction == "east" and not self.bot_bypassed:
            print("The Security Bot raises a buzzsaw! 'HALT. MAINTENANCE REQUIRED.' You cannot pass.")
            return

        if direction not in room.exits:
            print("You can't go that way.")
            return

        if direction in room.locked_exits:
            required_item = room.locked_exits[direction]
            if not self.player.has_item(required_item):
                print(f"ACCESS DENIED. You need a '{required_item}' to open this door.")
                return
            else:
                print(f"*(You swipe the {required_item}. The door slides open.)*")

        self.player.current_room = room.exits[direction]
        self.announce_room()

    def get_item(self, item_name):
        room = self.player.current_room
        
        if room.name == "Cargo Bay" and not self.gas_cleared:
            print("You choke on the toxic gas! It's too dangerous to search for items right now.")
            return

        if item_name == "pad" and "data pad" in room.items: item_name = "data pad"
            
        if item_name in room.items:
            item = room.items[item_name]
            if item.takable:
                del room.items[item_name]
                self.player.inventory[item_name] = item
                print(f"You picked up the {item.name}.")
            else:
                print(f"You can't carry the {item.name}.")
        else:
            print(f"You don't see a '{item_name}' here.")

    def fix_pipe(self):
        """New puzzle: Fixing the gas leak."""
        room = self.player.current_room
        if room.name != "Cargo Bay":
            print("There is nothing broken here to fix.")
            return
            
        if not self.player.has_item("heavy wrench"):
            print("You try to turn the rusted valve with your bare hands, but it won't budge. You need a tool.")
            return

        if self.gas_cleared:
            print("You already fixed the pipe.")
            return

        print(textwrap.fill("Using the Heavy Wrench, you tighten the ruptured valve. The screeching hiss stops, and the ventilation system clears the toxic gas from the room!", width=70))
        self.gas_cleared = True

    def give_item(self, target):
        if not target:
            print("Give what?")
            return

        room = self.player.current_room
        if room.name != "Mess Hall":
            print("There is no one here to give that to.")
            return
            
        if self.bot_bypassed:
            print("The bot is fully repaired and ignores you.")
            return
            
        if not self.player.has_item(target):
            print(f"You don't have a '{target}' to give.")
            return

        if target in ["coolant", "liquid coolant"]:
            print(textwrap.fill("You pour the Liquid Coolant over the bot's sparking, overheated joints. It beeps happily, retracts its buzzsaw, and rolls out of your way. The path east is clear!", width=70))
            self.bot_bypassed = True
            del self.player.inventory[target] 
            room.add_exit("east", self.rooms["engineering"])
        else:
            print("The bot scans the item and flashes a red light. 'INCORRECT MAINTENANCE MATERIAL.'")

    def read_item(self, target):
        if not target:
            print("Read what?")
            return

        if target in ["data pad", "pad"] and self.player.has_item("data pad"):
            print(textwrap.fill("LOG 404: The generator blew its fuses. I locked the spares in the Cargo Bay, but a pipe ruptured down there. Also, the Mess Hall security bot is overheating and blocking Engineering. Someone needs to get coolant from Medbay...", width=70))
        else:
            print("You can't read that.")

    def use_item(self, target):
        if not target:
            print("Use what?")
            return

        room = self.player.current_room

        if target in ["wrench", "heavy wrench"]:
            self.fix_pipe()
        elif target in ["fuses", "power fuses"]:
            if room.name == "Engineering":
                if not self.power_restored:
                    print(textwrap.fill("You slot the Power Fuses into the panel and throw the main breaker. The massive generator roars to life! Power is restored to the Escape Pod.", width=70))
                    self.power_restored = True
                    del self.player.inventory["power fuses"]
                else:
                    print("The power is already running.")
            else:
                print("There is nowhere to plug those in here.")
        elif target == "pod":
             print("You need to enter the pod first (go north).")
        else:
            print("You can't use that right now.")

    def process_command(self, command):
        command = command.lower().strip()
        command = command.replace("pick up ", "take ")
        command = command.replace("look around", "look")

        parts = command.split()
        if not parts:
            return

        verb = parts[0]
        shortcuts = {"n": "north", "s": "south", "e": "east", "w": "west", "i": "inventory", "inv": "inventory", "x": "examine"}
        if verb in shortcuts:
            verb = shortcuts[verb]

        target = " ".join(parts[1:]) if len(parts) > 1 else None

        # Win Condition Logic
        if self.player.current_room.name == "Escape Pod":
            if self.power_restored:
                print(textwrap.fill("\n*** YOU HIT THE LAUNCH BUTTON ***\nThe pod blasts away from Derelict Station Delta. You survive to fly another day. YOU WIN!", width=70))
                self.playing = False
                return
            else:
                print(textwrap.fill("You sit in the pilot seat, but the console is dead. The Escape Pod has no power. You need to fix the generator in Engineering!", width=70))
                # Push them back out
                self.move("south") 
                return

        if verb in ["quit", "exit"]:
            self.playing = False
            print("Transmission terminated. Thanks for playing!")
        elif verb == "look":
            self.look()
        elif verb in ["go", "move"] and target:
            if target in shortcuts:
                target = shortcuts[target]
            self.move(target)
        elif verb in ["north", "south", "east", "west"]:
            self.move(verb)
        elif verb in ["get", "take", "grab"]:
            if target: self.get_item(target)
            else: print("Take what?")
        elif verb in ["fix", "repair"]:
            self.fix_pipe()
        elif verb in ["read"]:
            self.read_item(target)
        elif verb in ["use", "insert"]:
            self.use_item(target)
        elif verb in ["give", "feed"]: 
            self.give_item(target)
        elif verb in ["examine", "inspect"]:
            if not target:
                print("Examine what?")
            else:
                room = self.player.current_room
                if target == "pad" and "data pad" in self.player.inventory: target = "data pad"
                
                if target in self.player.inventory:
                    self.display_text(self.player.inventory[target].description)
                elif target in room.items:
                    self.display_text(room.items[target].description)
                elif target in ["room", "around", "area"]:
                    self.display_text(room.description)
                else:
                    print(f"Sensors indicate nothing special about the '{target}'.")
        
        elif verb == "inventory":
            if self.player.inventory:
                items = [item.name for item in self.player.inventory.values()]
                print(f"Inventory: {', '.join(items)}")
            else:
                print("Your pockets are empty.")
        else:
            print("Command unrecognized. Try 'look', 'go [direction]', 'take [item]', 'fix', 'read [item]', 'use [item]', 'give [item]', 'examine [item]', or 'inventory'.")

    def run(self):
        print("="*50)
        print(" DERELICT STATION DELTA ".center(50))
        print("="*50)
        self.announce_room() 
        while self.playing:
            try:
                command = input("\n> ")
                self.process_command(command)
            except KeyboardInterrupt:
                self.playing = False
                print("\nTransmission terminated.")

if __name__ == "__main__":
    game = SpaceStationGame()
    game.run()