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
        self.max_items = 4 # THE NEW INVENTORY LIMIT!

    def has_item(self, item_name):
        return item_name.lower() in self.inventory

class DeepSeaGame:
    def __init__(self):
        self.rooms = {} 
        self.playing = True
        
        # --- Puzzle State Trackers ---
        self.tentacle_fed = False
        self.chip_freed = False
        self.dock_powered = False
        self.chip_installed = False
        
        self.setup_world()

    def setup_world(self):
        """Builds the massive Deep Sea game world."""
        # --- 1. Create Rooms ---
        hub = Room("Central Hub", "Water drips from the cracked glass dome above. The deep ocean looms outside. Corridors branch in all four directions.")
        quarters = Room("Crew Quarters", "Overturned bunk beds and scattered personal effects. It looks like a struggle happened here.")
        medbay = Room("Medical Bay", "Shattered glass and empty medical supplies. A faint emergency light blinks red.")
        lab = Room("Research Lab", "Microscopes and shattered vials litter the tables. An archway leads east to containment.")
        containment = Room("Specimen Containment", "A massive, shattered aquarium dominates the room. A giant, mutated Tentacle thrashes around angrily, guarding a keycard on the floor!")
        maintenance = Room("Maintenance Corridor", "A dark, cramped hallway. Pipes hiss with escaping steam.")
        locker_room = Room("Locker Room", "Rows of rusted metal lockers. It smells intensely of ozone and dried kelp.")
        flooded = Room("Flooded Storage", "The room is completely submerged in freezing seawater. It is difficult to move around.")
        server = Room("Server Room", "Towering mainframe computers sit dead. One of the server racks has a navigation chip welded tight into its slot.")
        generator = Room("Generator Room", "A massive geothermal generator hums quietly. There is a battery charging port on the console.")
        dock = Room("Bathysphere Dock", "The escape Bathysphere sits here! The console reads: 'ERROR. REQUIRES NAVIGATION CHIP AND CHARGED BATTERY.'")

        self.rooms["dock"] = dock
        self.rooms["server"] = server
        self.rooms["containment"] = containment
        self.rooms["generator"] = generator

        # --- 2. Create Items ---
        diving_suit = Item("Diving Suit", "A heavy, pressurized deep-sea suit and helmet. Essential for flooded areas.")
        empty_torch = Item("Empty Blowtorch", "An industrial cutting torch. It has no gas attached.")
        gas_canister = Item("Gas Canister", "A highly pressurized tank of cutting gas.")
        bait = Item("Mutant Bait", "A chunk of synthetic, foul-smelling fish meat. Mutants love this.")
        keycard = Item("Red Keycard", "A high-level security passcard.")
        dead_battery = Item("Dead Battery", "A heavy plasma battery. It has absolutely no charge left.")
        nav_chip = Item("Nav Chip", "A pristine, pre-programmed escape navigation chip.")
        charged_battery = Item("Charged Battery", "A plasma battery glowing with intense green energy.")
        working_torch = Item("Working Blowtorch", "An industrial cutting torch, fully fueled and ready to melt metal.")

        self.special_items = {
            "keycard": keycard,
            "nav chip": nav_chip,
            "charged battery": charged_battery,
            "working blowtorch": working_torch
        }

        # --- 3. Place Items ---
        quarters.add_item(diving_suit)
        hub.add_item(empty_torch)
        medbay.add_item(gas_canister)
        flooded.add_item(bait)
        locker_room.add_item(dead_battery)
        # Note: Keycard, Nav Chip, and Charged Battery must be EARNED through puzzles.

        # --- 4. Connect Rooms ---
        # Hub Connections
        hub.add_exit("north", quarters)
        hub.add_exit("south", dock)
        hub.add_exit("east", lab)
        hub.add_exit("west", maintenance)
        
        # North Wing
        quarters.add_exit("south", hub)
        quarters.add_exit("east", medbay)
        medbay.add_exit("west", quarters)
        
        # East Wing
        lab.add_exit("west", hub)
        lab.add_exit("east", containment)
        lab.add_exit("south", server)
        server.add_exit("north", lab)
        containment.add_exit("west", lab)
        
        # West Wing
        maintenance.add_exit("east", hub)
        maintenance.add_exit("north", locker_room)
        maintenance.add_exit("south", flooded)
        maintenance.add_exit("west", generator, locked_by="red keycard")
        locker_room.add_exit("south", maintenance)
        flooded.add_exit("north", maintenance)
        generator.add_exit("east", maintenance)
        
        # South Wing
        dock.add_exit("north", hub)

        self.player = Player(starting_room=hub)

    def display_text(self, text):
        print(textwrap.fill(text, width=70))

    def announce_room(self):
        room = self.player.current_room
        print(f"\n=== {room.name.upper()} ===")
        
        desc = room.description
        if room.name == "Specimen Containment" and self.tentacle_fed:
            desc = desc.replace("A giant, mutated Tentacle thrashes around angrily, guarding a keycard on the floor!", "The giant Tentacle is peacefully chewing on the bait in the corner.")
        if room.name == "Server Room" and self.chip_freed:
            desc = desc.replace("One of the server racks has a navigation chip welded tight into its slot.", "One of the server racks has a massive hole melted into it.")
            
        self.display_text(desc)

    def look(self):
        self.announce_room()
        room = self.player.current_room
        if room.items:
            item_names = [item.name for item in room.items.values()]
            print(f"\nYou notice: {', '.join(item_names)}")

        exits = ", ".join(self.player.current_room.exits.keys())
        if exits:
            print(f"Obvious Exits: {exits}")
        else:
            print("There are no obvious exits.")

    def move(self, direction):
        room = self.player.current_room
        
        if direction not in room.exits:
            print("You can't go that way.")
            return

        target_room = room.exits[direction]

        # HAZARD LOGIC: Entering flooded room without suit
        if target_room.name == "Flooded Storage" and not self.player.has_item("diving suit"):
            print(textwrap.fill("You step into the water, but the immense pressure and freezing temperature overwhelm you instantly! You gasp for air, but find only seawater. You have drowned...", width=70))
            self.playing = False
            return

        # Lock logic
        if direction in room.locked_exits:
            required_item = room.locked_exits[direction]
            if not self.player.has_item(required_item):
                print(f"ACCESS DENIED. You need a '{required_item}' to open this door.")
                return
            else:
                print(f"*(You swipe the {required_item}. The heavy bulkhead opens.)*")

        self.player.current_room = target_room
        self.announce_room()

    def get_all_items(self):
        room = self.player.current_room
        takable_names = [name for name, item in room.items.items() if item.takable]
        
        if not takable_names:
            print("There is nothing here to take.")
            return
            
        for name in takable_names:
            if len(self.player.inventory) >= self.player.max_items:
                print("\n*** Your inventory is full! You cannot carry any more items. ***")
                break
            
            item = room.items[name]
            self.player.inventory[name] = item
            del room.items[name]
            print(f"You picked up the {item.name}.")

    def get_item(self, item_name):
        if not item_name:
            print("Take what?")
            return
            
        if len(self.player.inventory) >= self.player.max_items:
            print("Your hands are full! You must 'drop [item]' before you can carry anything else.")
            return

        room = self.player.current_room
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

    def drop_item(self, item_name):
        """New Mechanic: Dropping items to manage inventory!"""
        if not item_name:
            print("Drop what?")
            return

        # Short aliases for dropping
        if item_name == "suit" and "diving suit" in self.player.inventory: item_name = "diving suit"
        if item_name == "torch" and "empty blowtorch" in self.player.inventory: item_name = "empty blowtorch"

        if item_name in self.player.inventory:
            item = self.player.inventory[item_name]
            del self.player.inventory[item_name]
            self.player.current_room.add_item(item)
            print(f"You dropped the {item.name} on the floor.")
        else:
            print(f"You don't have a '{item_name}' to drop.")

    def assemble_item(self, target):
        """New Mechanic: Crafting!"""
        if not target:
            print("Assemble what?")
            return

        if target in ["blowtorch", "torch", "working blowtorch"]:
            if self.player.has_item("empty blowtorch") and self.player.has_item("gas canister"):
                print(textwrap.fill("You securely attach the Gas Canister to the Empty Blowtorch. You twist the valve, and a bright blue cutting flame erupts from the nozzle. You have assembled the Working Blowtorch!", width=70))
                # Remove components
                del self.player.inventory["empty blowtorch"]
                del self.player.inventory["gas canister"]
                # Add assembled item
                self.player.inventory["working blowtorch"] = self.special_items["working blowtorch"]
            else:
                print("You don't have all the components needed to assemble a blowtorch (needs Empty Blowtorch + Gas Canister).")
        else:
            print(f"You don't know how to assemble a '{target}'.")

    def give_item(self, target):
        if not target:
            print("Give what?")
            return

        room = self.player.current_room
        if room.name != "Specimen Containment":
            print("There is nothing here to feed.")
            return
            
        if self.tentacle_fed:
            print("The creature is happily eating. Best leave it alone.")
            return
            
        if not self.player.has_item(target):
            print(f"You don't have '{target}' to give.")
            return

        if target in ["bait", "mutant bait"]:
            print(textwrap.fill("You toss the Mutant Bait into the corner. The giant Tentacle whips away from the center of the room to devour it, revealing the Red Keycard!", width=70))
            self.tentacle_fed = True
            del self.player.inventory[target] 
            room.add_item(self.special_items["keycard"]) 
        else:
            print("The tentacle slaps the item away violently. It wants raw meat!")

    def use_item(self, target):
        if not target:
            print("Use what?")
            return

        room = self.player.current_room

        if target in ["working blowtorch", "torch", "blowtorch"]:
            if room.name == "Server Room" and not self.chip_freed:
                if self.player.has_item("working blowtorch"):
                    print(textwrap.fill("Sparks fly as you melt through the welded server rack with the Working Blowtorch. The metal gives way, and the Nav Chip clatters to the floor!", width=70))
                    self.chip_freed = True
                    room.add_item(self.special_items["nav chip"])
                else:
                    print("You don't have a working blowtorch!")
            else:
                print("There is nothing to cut here.")
        
        elif target in ["dead battery", "battery"]:
            if room.name == "Generator Room":
                if self.player.has_item("dead battery"):
                    print(textwrap.fill("You plug the Dead Battery into the charging port. The generator hums loudly, and the battery glows bright green. It is now fully charged!", width=70))
                    del self.player.inventory["dead battery"]
                    self.player.inventory["charged battery"] = self.special_items["charged battery"]
                else:
                    print("You don't have a battery to charge.")
            else:
                print("There is nowhere to charge that here.")

        elif target in ["nav chip", "chip"] and room.name == "Bathysphere Dock":
            if self.player.has_item("nav chip"):
                print("You slot the Nav Chip into the Bathysphere console. Coordinates locked.")
                self.chip_installed = True
                del self.player.inventory["nav chip"]
                self.check_win()
            else:
                print("You don't have the chip.")

        elif target in ["charged battery"] and room.name == "Bathysphere Dock":
            if self.player.has_item("charged battery"):
                print("You slam the Charged Battery into the Bathysphere engine. Power levels at 100%.")
                self.dock_powered = True
                del self.player.inventory["charged battery"]
                self.check_win()
            else:
                print("You don't have a charged battery. (A dead one won't work!)")
        else:
            print("You can't use that here right now.")

    def check_win(self):
        if self.chip_installed and self.dock_powered:
            print(textwrap.fill("\n*** SYSTEMS ONLINE. LAUNCHING BATHYSPHERE. ***\nThe sub drops into the deep trench and speeds toward the surface. You survived Abyssal Station Omega! YOU WIN!", width=70))
            self.playing = False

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

        if verb in ["quit", "exit"]:
            self.playing = False
            print("You succumb to the depths. Thanks for playing!")
        elif verb == "look":
            self.look()
        elif verb in ["go", "move"] and target:
            if target in shortcuts: target = shortcuts[target]
            self.move(target)
        elif verb in ["north", "south", "east", "west"]:
            self.move(verb)
        elif verb in ["get", "take", "grab"]:
            if target == "all": self.get_all_items()
            else: self.get_item(target)
        elif verb in ["drop", "leave"]: # NEW COMMAND
            self.drop_item(target)
        elif verb in ["assemble", "craft", "combine"]: # NEW COMMAND
            self.assemble_item(target)
        elif verb in ["use", "insert", "charge"]:
            self.use_item(target)
        elif verb in ["give", "feed", "throw"]: 
            self.give_item(target)
        elif verb in ["examine", "inspect"]:
            if not target:
                print("Examine what?")
            else:
                room = self.player.current_room
                if target in self.player.inventory:
                    self.display_text(self.player.inventory[target].description)
                elif target in room.items:
                    self.display_text(room.items[target].description)
                elif target in ["room", "around", "area"]:
                    self.display_text(room.description)
                else:
                    print(f"You don't see anything special about the '{target}'.")
        
        elif verb == "inventory":
            count = len(self.player.inventory)
            print(f"Inventory ({count}/{self.player.max_items}):")
            if count > 0:
                items = [item.name for item in self.player.inventory.values()]
                print(f" - {', '.join(items)}")
            else:
                print(" - Your hands are empty.")
        else:
            print("Command unrecognized. Try 'look', 'go [direction]', 'take [item]', 'drop [item]', 'assemble [item]', 'use [item]', 'feed [item]', or 'inventory'.")

    def run(self):
        print("="*60)
        print(" ABYSSAL STATION OMEGA: HARDCORE SURVIVAL ".center(60))
        print("="*60)
        print("(Warning: Inventory is strictly limited to 4 items!)")
        self.announce_room() 
        while self.playing:
            try:
                command = input("\n> ")
                self.process_command(command)
            except KeyboardInterrupt:
                self.playing = False
                print("\nFarewell!")

if __name__ == "__main__":
    game = DeepSeaGame()
    game.run()