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

class PyramidGame:
    def __init__(self):
        self.rooms = {} 
        self.playing = True
        
        # --- Puzzle State Trackers ---
        self.secret_door_open = False
        self.altar_activated = False
        
        self.setup_world()

    def setup_world(self):
        """Builds the Egyptian Pyramid game world."""
        # --- 1. Create Rooms ---
        tomb = Room("Sarcophagus Chamber", "You awake in a dusty, dimly lit burial chamber. A massive open sarcophagus lies in the center. A doorway leads north.")
        corridor = Room("Painted Corridor", "A long hallway covered in ancient, faded hieroglyphs. Massive Stone Doors block the exit to the north.")
        quarters = Room("Priest's Quarters", "A ruined living area for the high priests. One of the stone blocks on the east wall looks oddly loose, jutting out slightly.")
        shrine = Room("Shrine of Anubis", "A quiet room dedicated to the jackal god. A stone altar sits in the center with a scarab-shaped indentation on its surface.")
        treasury = Room("Hidden Treasury", "A glittering room filled with ancient gold! It is completely sealed off from the outside world.")
        desert = Room("Desert Outside", "Blinding sunlight hits your eyes. You feel the hot desert wind. You escaped the pyramid!")

        self.rooms["corridor"] = corridor
        self.rooms["treasury"] = treasury
        self.rooms["desert"] = desert

        # --- 2. Create Items ---
        wrappings = Item("Dusty Wrappings", "Old linen bandages. They smell like dust and time.")
        torch = Item("Wooden Torch", "A sturdy wooden torch, currently unlit but highly flammable.")
        jar = Item("Canopic Jar", "A small clay jar used in mummification. Better not look inside.")
        dagger = Item("Silver Dagger", "A beautifully crafted ceremonial dagger.")
        scarab = Item("Golden Scarab", "A heavy, solid gold beetle pulsing with strange, warm energy.")

        self.special_items = {
            "scarab": scarab
        }

        # --- 3. Place Items ---
        tomb.add_item(wrappings)
        
        # Put multiple items here so the player can test "take all"!
        quarters.add_item(torch)
        quarters.add_item(jar)
        quarters.add_item(dagger)
        
        treasury.add_item(scarab)

        # --- 4. Connect Rooms ---
        tomb.add_exit("north", corridor)
        corridor.add_exit("south", tomb)
        
        corridor.add_exit("east", quarters)
        quarters.add_exit("west", corridor)
        
        corridor.add_exit("west", shrine)
        shrine.add_exit("east", corridor)

        # The Treasury is hidden until the wall is pushed, but we'll lock it with the torch just in case!
        quarters.add_exit("east", treasury, locked_by="wooden torch")
        treasury.add_exit("west", quarters)

        self.player = Player(starting_room=tomb)

    def display_text(self, text):
        print(textwrap.fill(text, width=70))

    def announce_room(self):
        room = self.player.current_room
        print(f"\n=== {room.name.upper()} ===")
        
        desc = room.description
        if room.name == "Painted Corridor" and self.altar_activated:
            desc = desc.replace("Massive Stone Doors block the exit to the north.", "The Massive Stone Doors have ground open, revealing sunlight to the north!")
        if room.name == "Priest's Quarters" and self.secret_door_open:
            desc = desc.replace("One of the stone blocks on the east wall looks oddly loose, jutting out slightly.", "The east wall has slid open, revealing a dark passage.")
            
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

        if direction in room.locked_exits:
            required_item = room.locked_exits[direction]
            if not self.player.has_item(required_item):
                if required_item == "wooden torch":
                    print("You peer into the passage, but it is pitch black. You will fall into a spike pit without a light source!")
                else:
                    print(f"The way is locked. You need a '{required_item}' to go that way.")
                return
            else:
                if required_item == "wooden torch":
                    print("*(You light the Wooden Torch to illuminate the dark passage safely.)*")

        # Secret door check
        if room.name == "Priest's Quarters" and direction == "east" and not self.secret_door_open:
            print("You bump into a solid stone wall. There is no obvious exit that way yet.")
            return

        self.player.current_room = room.exits[direction]
        self.announce_room()

    def get_all_items(self):
        """The newly requested 'take all' logic!"""
        room = self.player.current_room
        
        # Build a list of items that can actually be taken
        takable_names = [name for name, item in room.items.items() if item.takable]
        
        if not takable_names:
            print("There is nothing here to take.")
            return
            
        for name in takable_names:
            item = room.items[name]
            self.player.inventory[name] = item
            del room.items[name] # Remove it from the room
            print(f"You picked up the {item.name}.")

    def get_item(self, item_name):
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
            print(f"You don't see a '{item_name}' here. Have you looked around first?")

    def push_wall(self):
        """Puzzle: Pushing the loose stone block."""
        room = self.player.current_room
        if room.name != "Priest's Quarters":
            print("You push against the walls, but they are solid stone. Nothing happens.")
            return
            
        if self.secret_door_open:
            print("You already opened the secret door here.")
            return

        print(textwrap.fill("You lean your weight against the loose stone block. With a grinding shower of dust, a section of the wall slides back, revealing a passage to the east!", width=70))
        self.secret_door_open = True

    def use_item(self, target):
        if not target:
            print("Use what?")
            return

        room = self.player.current_room

        if target in ["scarab", "golden scarab"]:
            if room.name == "Shrine of Anubis":
                if not self.altar_activated:
                    if self.player.has_item("golden scarab"):
                        print(textwrap.fill("You press the Golden Scarab into the indentation on the altar. The ground shakes! Outside in the corridor, the Massive Stone Doors slowly grind open.", width=70))
                        self.altar_activated = True
                        del self.player.inventory["golden scarab"]
                        # Unlock the final door
                        self.rooms["corridor"].add_exit("north", self.rooms["desert"])
                    else:
                        print("You don't have the scarab!")
                else:
                    print("The altar is already glowing. Its mechanism has been triggered.")
            else:
                print("There is nowhere to place the scarab here.")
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
        if self.player.current_room.name == "Desert Outside":
            print(textwrap.fill("\n*** CONGRATULATIONS! ***\nYou survived the traps, solved the puzzles, and escaped with your life!", width=70))
            self.playing = False
            return

        if verb in ["quit", "exit"]:
            self.playing = False
            print("The tomb claims another soul. Thanks for playing!")
        elif verb == "look":
            self.look()
        elif verb in ["go", "move"] and target:
            if target in shortcuts:
                target = shortcuts[target]
            self.move(target)
        elif verb in ["north", "south", "east", "west"]:
            self.move(verb)
        elif verb in ["get", "take", "grab"]:
            if not target:
                print("Take what? (You can type 'take all')")
            elif target == "all":
                self.get_all_items()
            else:
                self.get_item(target)
        elif verb in ["push", "punch", "press"]:
            self.push_wall()
        elif verb in ["use", "place", "insert"]:
            self.use_item(target)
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
            if self.player.inventory:
                items = [item.name for item in self.player.inventory.values()]
                print(f"Inventory: {', '.join(items)}")
            else:
                print("Your pockets are empty.")
        else:
            print("Command unrecognized. Try 'look', 'go [direction]', 'take [item]', 'take all', 'push', 'use [item]', 'examine [item]', or 'inventory'.")

    def run(self):
        print("="*50)
        print(" ESCAPE THE PYRAMID ".center(50))
        print("="*50)
        self.announce_room() 
        while self.playing:
            try:
                command = input("\n> ")
                self.process_command(command)
            except KeyboardInterrupt:
                self.playing = False
                print("\nFarewell!")

if __name__ == "__main__":
    game = PyramidGame()
    game.run()