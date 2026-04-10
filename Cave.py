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
        self.max_items = 3 # ULTRA HARD INVENTORY LIMIT

    def has_item(self, item_name):
        return item_name.lower() in self.inventory

class CaveGame:
    def __init__(self):
        self.rooms = {} 
        self.playing = True
        
        # --- Unique Puzzle State Trackers ---
        self.rope_tied = False
        self.monster_distracted = False
        
        self.setup_world()

    def setup_world(self):
        """Builds the subterranean cave network."""
        # --- 1. Create Rooms ---
        entrance = Room("Cave Entrance", "Sunlight filters in from above. A cold draft blows from a dark tunnel to the north. If you have the treasure, you can 'escape' here.")
        crawlspace = Room("Tight Crawlspace", "A claustrophobic tunnel. The jagged rocks scrape against your shoulders.")
        cache = Room("Miner's Cache", "An abandoned mining camp. Rotting wooden beams support the ceiling.")
        crystal = Room("Crystal Cavern", "Beautiful, fragile quartz crystals cover the walls. A passageway leads west.")
        chasm = Room("Chasm Edge", "The floor drops away into a bottomless pit. There is a sturdy stalagmite near the edge. You might be able to go down if you secure a line.")
        abyss = Room("The Abyss", "A freezing, pitch-black subterranean river basin at the bottom of the rope.")
        lair = Room("The Lair", "A massive cavern smelling of decay. The Blind Crawler, a horrific eyeless beast, rests in the center, listening intently. The Ancient Geode is here!")

        self.rooms["entrance"] = entrance
        self.rooms["chasm"] = chasm
        self.rooms["abyss"] = abyss
        self.rooms["lair"] = lair

        # --- 2. Create Items ---
        helmet = Item("Mining Helmet", "A hardhat with a powerful headlamp.")
        rope = Item("Sturdy Rope", "50 feet of braided nylon rope.")
        rock = Item("Loose Rock", "A heavy, solid chunk of limestone.")
        dynamite = Item("Old Dynamite", "A sweating, highly unstable stick of dynamite.")
        geode = Item("Ancient Geode", "A massive, glowing purple geode. It is incredibly heavy.")

        self.special_items = {
            "geode": geode
        }

        # --- 3. Place Items ---
        cache.add_item(helmet)
        cache.add_item(rope)
        cache.add_item(dynamite)
        crystal.add_item(rock)
        
        # The geode is in the lair, but trying to take it normally is a death trap!
        lair.add_item(geode)

        # --- 4. Connect Rooms ---
        entrance.add_exit("north", crawlspace)
        crawlspace.add_exit("south", entrance)
        
        crawlspace.add_exit("north", crystal)
        crystal.add_exit("south", crawlspace)
        
        crystal.add_exit("east", cache)
        cache.add_exit("west", crystal)
        
        crystal.add_exit("west", chasm)
        chasm.add_exit("east", crystal)
        
        # Downward exit is blocked until rope is tied!
        abyss.add_exit("up", chasm)
        abyss.add_exit("north", lair)
        lair.add_exit("south", abyss)

        self.player = Player(starting_room=entrance)

    def display_text(self, text):
        print(textwrap.fill(text, width=70))

    def announce_room(self):
        room = self.player.current_room
        print(f"\n=== {room.name.upper()} ===")
        
        desc = room.description
        if room.name == "Chasm Edge" and self.rope_tied:
            desc = desc.replace("You might be able to go down if you secure a line.", "A sturdy rope is tied to the stalagmite, dangling down into the darkness.")
        if room.name == "The Lair" and self.monster_distracted:
            desc = desc.replace("The Blind Crawler, a horrific eyeless beast, rests in the center, listening intently.", "The Blind Crawler is frantically clawing at the far wall, distracted by a loud noise!")
            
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
            # Special check for the rope puzzle
            if direction == "down" and room.name == "Chasm Edge" and not self.rope_tied:
                print("Are you crazy? If you jump down there without securing a rope, you will fall to your death.")
                return
            print("You can't go that way.")
            return

        target_room = room.exits[direction]

        # HAZARD LOGIC: Entering dark rooms
        dark_rooms = ["Chasm Edge", "The Abyss", "The Lair"]
        if target_room.name in dark_rooms and not self.player.has_item("mining helmet"):
            print(textwrap.fill("You stumble blindly into the pitch-black cavern. Your foot catches on a jagged rock, and you plummet into a bottomless ravine. You have died.", width=70))
            self.playing = False
            return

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
                print("\n*** Your backpack is full! (Max 3 items) ***")
                break
                
            # DEATH TRAP LOGIC
            if name == "ancient geode" and room.name == "The Lair" and not self.monster_distracted:
                print(textwrap.fill("As your hands touch the Geode, it shifts slightly against the stone floor. The tiny scraping noise is all the Blind Crawler needs. It lunges with terrifying speed, tearing you to shreds! You have died.", width=70))
                self.playing = False
                return
            
            item = room.items[name]
            self.player.inventory[name] = item
            del room.items[name]
            print(f"You picked up the {item.name}.")

    def get_item(self, item_name):
        if not item_name:
            print("Take what?")
            return
            
        if len(self.player.inventory) >= self.player.max_items:
            print("Your backpack is full! (Max 3 items). You must 'drop [item]' first.")
            return

        room = self.player.current_room
        
        # Handle geode short name
        if item_name == "geode" and "ancient geode" in room.items: item_name = "ancient geode"
        
        if item_name in room.items:
            # DEATH TRAP LOGIC
            if item_name == "ancient geode" and room.name == "The Lair" and not self.monster_distracted:
                print(textwrap.fill("As your hands touch the Geode, it shifts slightly against the stone floor. The tiny scraping noise is all the Blind Crawler needs. It lunges with terrifying speed, tearing you to shreds! You have died.", width=70))
                self.playing = False
                return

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
        if not item_name:
            print("Drop what?")
            return

        if item_name == "helmet" and "mining helmet" in self.player.inventory: item_name = "mining helmet"
        if item_name == "rope" and "sturdy rope" in self.player.inventory: item_name = "sturdy rope"
        if item_name == "rock" and "loose rock" in self.player.inventory: item_name = "loose rock"
        if item_name == "dynamite" and "old dynamite" in self.player.inventory: item_name = "old dynamite"
        if item_name == "geode" and "ancient geode" in self.player.inventory: item_name = "ancient geode"

        if item_name in self.player.inventory:
            # Check if they drop the helmet in the dark!
            room = self.player.current_room
            if item_name == "mining helmet" and room.name in ["Chasm Edge", "The Abyss", "The Lair"]:
                print(textwrap.fill("You drop your only light source. Blinded by the absolute darkness, you panic, slip on the wet stone, and crack your skull. You have died.", width=70))
                self.playing = False
                return

            item = self.player.inventory[item_name]
            del self.player.inventory[item_name]
            self.player.current_room.add_item(item)
            print(f"You dropped the {item.name} on the floor.")
        else:
            print(f"You don't have a '{item_name}' to drop.")

    def tie_rope(self):
        """Mechanic: Anchoring the rope."""
        room = self.player.current_room
        if room.name != "Chasm Edge":
            print("There is nothing to tie the rope to here.")
            return
            
        if not self.player.has_item("sturdy rope"):
            print("You don't have a rope to tie!")
            return

        if self.rope_tied:
            print("The rope is already securely tied.")
            return

        print(textwrap.fill("You loop the Sturdy Rope around the thick limestone stalagmite with a secure knot, tossing the rest into the pit. You can now safely climb 'down'.", width=70))
        self.rope_tied = True
        del self.player.inventory["sturdy rope"] # It leaves your inventory to become a fixture!
        room.add_exit("down", self.rooms["abyss"])

    def throw(self, target):
        if not target:
            print("Throw what?")
            return
            
        item_name = "loose rock" if target == "rock" and self.player.has_item("loose rock") else target
            
        if not self.player.has_item(item_name):
            print(f"You don't have a '{target}' to throw.")
            return

        room = self.player.current_room
        item = self.player.inventory[item_name]

        # STEALTH PUZZLE LOGIC
        if room.name == "The Lair" and item.name == "Loose Rock":
            print(textwrap.fill("You hurl the Loose Rock as far as you can. It shatters against the far cavern wall with a sharp CRACK! The Blind Crawler shrieks and charges toward the noise, leaving the center of the room unguarded!", width=70))
            self.monster_distracted = True
            del self.player.inventory[item_name] 
            return

        # Dynamite trap logic
        if item.name == "Old Dynamite":
            print(textwrap.fill("You throw the highly unstable Old Dynamite. The impact triggers a massive explosion! The ceiling collapses, burying you alive. You have died.", width=70))
            self.playing = False
            return

        print(f"You throw the {item.name}. It clatters against the ground.")
        room.add_item(item)
        del self.player.inventory[item_name]

    def use_item(self, target):
        if not target:
            print("Use what?")
            return

        if target in ["rope", "sturdy rope"]:
            self.tie_rope()
        elif target in ["dynamite", "old dynamite", "light dynamite", "ignite dynamite"]:
            print(textwrap.fill("You spark the Old Dynamite. It detonates instantly in your hands! A massive cave-in ensues. You have died.", width=70))
            self.playing = False
        else:
            print("You can't use that right now. Try 'throw' or 'tie'.")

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
            print("You surrender to the dark. Thanks for playing!")
        elif verb == "look":
            self.look()
        elif verb in ["go", "move"] and target:
            if target in shortcuts: target = shortcuts[target]
            self.move(target)
        elif verb in ["north", "south", "east", "west", "up", "down"]:
            self.move(verb)
        elif verb in ["get", "take", "grab"]:
            if target == "all": self.get_all_items()
            else: self.get_item(target)
        elif verb in ["drop", "leave"]: 
            self.drop_item(target)
        elif verb in ["tie", "anchor", "secure"]: 
            self.tie_rope()
        elif verb in ["throw", "toss"]: 
            self.throw(target)
        elif verb in ["use", "light", "ignite"]:
            self.use_item(target)
        elif verb in ["escape", "leave"]:
            if self.player.current_room.name == "Cave Entrance":
                if self.player.has_item("ancient geode"):
                    print(textwrap.fill("\n*** YOU ESCAPED! ***\nYou step back into the blinding sunlight, hauling the massive, priceless Ancient Geode with you. You survived the Abyssal Descent and became rich beyond your wildest dreams!", width=70))
                    self.playing = False
                else:
                    print("You can escape now, but you will leave empty-handed. Go back down and find the treasure!")
            else:
                print("You can only escape from the Cave Entrance!")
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
            print(f"Backpack ({count}/{self.player.max_items}):")
            if count > 0:
                items = [item.name for item in self.player.inventory.values()]
                print(f" - {', '.join(items)}")
            else:
                print(" - Your backpack is empty.")
        else:
            print("Command unrecognized. Try 'look', 'go [direction]', 'take [item]', 'drop [item]', 'tie rope', 'throw [item]', 'escape', or 'inventory'.")

    def run(self):
        print("="*60)
        print(" THE ABYSSAL DESCENT ".center(60))
        print("="*60)
        print("(Warning: Inventory is strictly limited to 3 items!)")
        self.announce_room() 
        while self.playing:
            try:
                command = input("\n> ")
                self.process_command(command)
            except KeyboardInterrupt:
                self.playing = False
                print("\nFarewell!")

if __name__ == "__main__":
    game = CaveGame()
    game.run()