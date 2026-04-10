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

class AdvancedZork:
    def __init__(self):
        self.rooms = {} 
        self.playing = True
        
        # --- Puzzle State Trackers ---
        self.crate_opened = False
        self.portal_active = False
        self.grave_dug = False
        self.ghost_fed = False
        
        self.setup_world()

    def setup_world(self):
        """Builds the Hard Mode game world."""
        # --- 1. Create Rooms ---
        west_house = Room("West of House", "You are standing in an open field west of a white house. To the east is a boarded front door.")
        north_house = Room("North of House", "You are facing the north side of the house. A low stone wall blocks access to the garden to the north. A creepy path leads east.")
        garden = Room("Overgrown Garden", "A tangled mess of thorny vines. A narrow path leads north.")
        shed = Room("Old Tool Shed", "A creaky wooden shed smelling of oil. It is cluttered with rusted junk.")
        graveyard = Room("Foggy Graveyard", "Rows of ancient tombstones vanish into the fog. One patch of dirt looks recently disturbed.")
        house_entrance = Room("House Entrance", "You are at the front door. The door is thick oak and firmly shut with a heavy iron lock.")
        
        living_room = Room("Living Room", "It is dark and dusty. Corridors lead north and east. Stairs go up, and down to the cellar.")
        library = Room("Torch-Lit Library", "Tall bookshelves stretch to the ceiling, illuminated by eternally burning torches.")
        kitchen = Room("Ruined Kitchen", "The remains of an old kitchen. The east wall has a crumbling plaster section. An archway leads south.")
        pantry = Room("Dusty Pantry", "A forgotten storage closet hidden behind the walls. The air is terribly stale.")
        dining_room = Room("Dining Room", "A long dining table sits in the dark. A translucent, Hungry Ghost floats here, complaining about his empty stomach!")
        
        bedroom = Room("Master Bedroom", "A grand but decaying bedroom. A draft comes from a set of glass doors leading east.")
        balcony = Room("Iron Balcony", "You stand on a rusted iron balcony overlooking the foggy grounds below.")
        
        basement = Room("Damp Basement", "A dark, damp cellar. A bizarre stone idol sits here with its mouth wide open. A heavy wooden crate sits in the corner.")
        sanctum = Room("Secret Sanctum", "A large stone archway stands here. The portal inside it is dark and dormant. There is a crystal-shaped slot on the pedestal.")

        self.rooms["garden"] = garden
        self.rooms["pantry"] = pantry
        self.rooms["sanctum"] = sanctum

        # --- 2. Create Items ---
        rubber_duck = Item("Rubber Duck", "A yellow rubber duck. It squeaks when squeezed.")
        rusty_key = Item("Rusty Key", "An old, heavy iron key. It looks like a front door key.")
        heavy_statue = Item("Heavy Statue", "A gargoyle bolted to the ground.", takable=False)
        ancient_tome = Item("Ancient Tome", "A heavy book. If you 'read tome', you might learn something.")
        brass_lantern = Item("Brass Lantern", "An old brass lantern. It casts a warm light.")
        crowbar = Item("Iron Crowbar", "A sturdy iron crowbar, perfect for prying things open.")
        glowing_crystal = Item("Glowing Crystal", "A magical crystal that pulses with blue light.")
        
        # New Items
        shovel = Item("Old Shovel", "A rusted shovel. Good for digging.")
        moldy_pie = Item("Moldy Pie", "A deeply disgusting, centuries-old pie. A ghost might love it.")

        # Save special items to access via events
        self.special_items = {
            "crystal": glowing_crystal,
            "key": rusty_key,
            "crowbar": crowbar
        }

        # --- 3. Place Items ---
        west_house.add_item(rubber_duck)
        north_house.add_item(heavy_statue)
        library.add_item(ancient_tome)
        pantry.add_item(brass_lantern)
        shed.add_item(shovel)
        balcony.add_item(moldy_pie)

        # --- 4. Connect Rooms ---
        west_house.add_exit("north", north_house)
        west_house.add_exit("east", house_entrance)
        north_house.add_exit("south", west_house)
        north_house.add_exit("east", graveyard)
        graveyard.add_exit("west", north_house)
        
        garden.add_exit("north", shed)
        shed.add_exit("south", garden)
        
        house_entrance.add_exit("west", west_house)
        house_entrance.add_exit("east", living_room, locked_by="rusty key")
        living_room.add_exit("west", house_entrance)
        living_room.add_exit("north", library)
        living_room.add_exit("east", kitchen)
        library.add_exit("south", living_room)
        kitchen.add_exit("west", living_room)
        kitchen.add_exit("south", dining_room)
        dining_room.add_exit("north", kitchen)
        
        living_room.add_exit("up", bedroom)
        bedroom.add_exit("down", living_room)
        bedroom.add_exit("east", balcony)
        balcony.add_exit("west", bedroom)

        living_room.add_exit("down", basement, locked_by="brass lantern") 
        basement.add_exit("up", living_room)

        self.player = Player(starting_room=west_house)

    def display_text(self, text):
        print(textwrap.fill(text, width=70))

    def announce_room(self):
        room = self.player.current_room
        print(f"\n=== {room.name.upper()} ===")
        
        # Dynamic Descriptions based on states
        desc = room.description
        if room.name == "Foggy Graveyard" and self.grave_dug:
            desc = desc.replace("One patch of dirt looks recently disturbed.", "There is an open grave here.")
        if room.name == "Damp Basement" and self.crate_opened:
            desc = desc.replace("A heavy wooden crate sits in the corner.", "The smashed remains of a wooden crate lie in the corner.")
        if room.name == "Dining Room" and self.ghost_fed:
            desc = desc.replace("A translucent, Hungry Ghost floats here, complaining about his empty stomach!", "The room is remarkably peaceful now that the ghost is gone.")
            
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
                if required_item == "brass lantern":
                    print("It is pitch black down there. You need a light source to proceed safely.")
                else:
                    print(f"The way is locked. You need a '{required_item}' to go that way.")
                return
            else:
                print(f"*(You use the {required_item} to proceed.)*")

        self.player.current_room = room.exits[direction]
        self.announce_room()

    def get_item(self, item_name):
        room = self.player.current_room
        
        if item_name == "pie" and "moldy pie" in room.items:
            item_name = "moldy pie"
            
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

    def jump(self):
        room = self.player.current_room
        if room.name == "North of House":
            print("You take a running leap and vault over the low stone wall!")
            self.player.current_room = self.rooms["garden"]
            self.rooms["garden"].add_exit("jump", room) 
            self.announce_room()
        elif room.name == "Overgrown Garden":
            print("You vault back over the wall.")
            self.player.current_room = self.rooms["garden"].exits["jump"]
            self.announce_room()
        else:
            print("You jump up and down excitedly. Nothing else happens.")

    def dig(self):
        room = self.player.current_room
        if room.name != "Foggy Graveyard":
            print("The ground is too hard to dig here.")
            return
            
        if not self.player.has_item("old shovel"):
            print("You scrape at the dirt with your hands, but you need a proper tool to dig.")
            return

        if self.grave_dug:
            print("You already dug up this grave.")
            return

        print(textwrap.fill("Using the Old Shovel, you dig into the loose dirt. Your shovel strikes something hard... It's a Rusty Key!", width=70))
        self.grave_dug = True
        room.add_item(self.special_items["key"])

    def punch(self):
        room = self.player.current_room
        if room.name == "Ruined Kitchen":
            if "east" not in room.exits:
                print("You reel back and punch the crumbling plaster wall. It collapses, revealing a hidden room to the east!")
                pantry = self.rooms["pantry"]
                room.add_exit("east", pantry)
                pantry.add_exit("west", room)
            else:
                print("You already broke the wall here.")
        else:
            print("You punch the air aggressively. Take that, air!")

    def give_item(self, target):
        if not target:
            print("Give what?")
            return

        room = self.player.current_room
        item_to_give = "moldy pie" if target == "pie" else target

        if room.name != "Dining Room":
            print("There is no one here to give that to.")
            return
            
        if self.ghost_fed:
            print("The ghost is already gone.")
            return
            
        if not self.player.has_item(item_to_give):
            print(f"You don't have a '{target}' to give.")
            return

        if item_to_give == "moldy pie":
            print(textwrap.fill("You offer the Moldy Pie to the Hungry Ghost. He devours it in one bite, burps loudly, and vanishes into thin air! As he fades, an Iron Crowbar drops to the floor with a clatter.", width=70))
            self.ghost_fed = True
            del self.player.inventory[item_to_give] 
            room.add_item(self.special_items["crowbar"]) 
        else:
            print("The ghost sniffs the item and wails, 'I don't want THAT! Bring me some real food!'")

    def pry_crate(self):
        room = self.player.current_room
        if room.name != "Damp Basement":
            print("There is nothing here to pry open.")
            return
            
        if not self.player.has_item("iron crowbar"):
            print("You try to pry the crate open with your bare hands. You need a tool.")
            return

        if self.crate_opened:
            print("You already smashed the crate open.")
            return

        print(textwrap.fill("Using the Iron Crowbar, you pry the lid off the heavy wooden crate. Inside you find a Glowing Crystal!", width=70))
        self.crate_opened = True
        room.add_item(self.special_items["crystal"])

    def throw(self, target):
        if not target:
            print("Throw what?")
            return
            
        item_name = "rubber duck" if target == "duck" and self.player.has_item("rubber duck") else target
            
        if not self.player.has_item(item_name):
            print(f"You don't have a '{target}' in your inventory to throw.")
            return

        room = self.player.current_room
        item = self.player.inventory[item_name]

        if room.name == "Damp Basement" and item.name == "Rubber Duck":
            print(textwrap.fill("You toss the Rubber Duck straight into the open maw of the stone idol. The idol's stone eyes flash a brilliant red! A secret stone door grinds open to the north.", width=70))
            room.add_exit("north", self.rooms["sanctum"])
            del self.player.inventory[item_name] 
            return

        print(f"You throw the {item.name}. It lands on the ground with a thud.")
        room.add_item(item)
        del self.player.inventory[item_name]

    def read_item(self, target):
        if not target:
            print("Read what?")
            return

        if target in ["ancient tome", "tome"] and self.player.has_item("ancient tome"):
            print(textwrap.fill("You open the heavy leather cover. The pages read: 'To flee this realm, feed the idol its rubber prize. But to power the gate, seek the iron crowbar. It belongs to the gluttonous spirit of the dining hall...'", width=70))
        else:
            print("You can't read that.")

    def use_item(self, target):
        if not target:
            print("Use what?")
            return

        if target in ["crowbar", "iron crowbar"]:
            self.pry_crate()
        elif target in ["shovel", "old shovel"]:
            self.dig()
        elif target in ["crystal", "glowing crystal"] and self.player.current_room.name == "Secret Sanctum":
            if self.player.has_item("glowing crystal"):
                print(textwrap.fill("You slot the Glowing Crystal into the pedestal. The archway roars to life, swirling with blue energy! You step through the portal and escape... YOU WIN!", width=70))
                self.playing = False
            else:
                print("You don't have the crystal!")
        else:
            print("You can't use that here right now.")

    def process_command(self, command):
        command = command.lower().strip()
        command = command.replace("pick up ", "take ")
        command = command.replace("look around", "look")

        parts = command.split()
        if not parts:
            return

        verb = parts[0]
        shortcuts = {"n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down", "i": "inventory", "inv": "inventory", "x": "examine"}
        if verb in shortcuts:
            verb = shortcuts[verb]

        target = " ".join(parts[1:]) if len(parts) > 1 else None

        if verb in ["quit", "exit"]:
            self.playing = False
            print("Thanks for playing!")
        elif verb == "look":
            self.look()
        elif verb in ["go", "move"] and target:
            if target in shortcuts:
                target = shortcuts[target]
            self.move(target)
        elif verb in ["north", "south", "east", "west", "up", "down"]:
            self.move(verb)
        elif verb in ["get", "take", "grab"]:
            if target: self.get_item(target)
            else: print("Take what?")
        elif verb == "jump":
            self.jump()
        elif verb in ["punch", "hit", "strike"]:
            self.punch()
        elif verb in ["throw", "toss"]:
            self.throw(target)
        elif verb in ["read"]:
            self.read_item(target)
        elif verb in ["use", "pry"]:
            self.use_item(target)
        elif verb == "dig": 
            self.dig()
        elif verb in ["give", "feed", "offer"]: 
            self.give_item(target)
        elif verb in ["examine", "inspect"]:
            if not target:
                print("Examine what?")
            else:
                room = self.player.current_room
                if target == "pie" and "moldy pie" in self.player.inventory: target = "moldy pie"
                if target == "duck" and "rubber duck" in self.player.inventory: target = "rubber duck"
                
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
                print("You are empty-handed.")
        else:
            print("I don't understand. Try 'look', 'go [direction]', 'take [item]', 'jump', 'punch', 'throw [item]', 'read [item]', 'use [item]', 'dig', 'give [item]', 'examine [item]', or 'inventory'.")

    def run(self):
        print("="*50)
        print(" WELCOME TO THE CURSED ESTATE: HARD MODE ".center(50))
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
    game = AdvancedZork()
    game.run()