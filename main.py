"""
PyGotchy - A virtual pet simmulator inspired by the classic Tamagotchi. Made with Python. Runs in the terminal.
This is my submission for the Code In Place 2026's final project.
"""

# time - used for delays (like time.sleep) and tracking action cooldowns
# datetime - used to show the current date and time on screen
# random - used to pick random sounds and random events
import time
import datetime
import random

# blessed - this library lets us control the terminal (move cursor, colors, read keys)
from blessed import Terminal

# pygame - only the mixer part is used here to play sound effects (.wav files)
import pygame

def show_welcome_screen(term):
    """Display a big blocky ASCII art welcome title for 3 seconds."""
    title = [
        "██████╗ ██╗   ██╗ ██████╗  ██████╗ ████████╗ ██████╗██╗  ██╗██╗   ██╗",
        "██╔══██╗╚██╗ ██╔╝██╔════╝ ██╔═══██╗╚══██╔══╝██╔════╝██║  ██║╚██╗ ██╔╝",
        "██████╔╝ ╚████╔╝ ██║  ███╗██║   ██║   ██║   ██║     ███████║ ╚████╔╝ ",
        "██╔═══╝   ╚██╔╝  ██║   ██║██║   ██║   ██║   ██║     ██╔══██║  ╚██╔╝  ",
        "██║        ██║   ╚██████╔╝╚██████╔╝   ██║   ╚██████╗██║  ██║   ██║   ",
        "╚═╝        ╚═╝    ╚═════╝  ╚═════╝    ╚═╝    ╚═════╝╚═╝  ╚═╝   ╚═╝   ",
    ]


    print(term.clear)

    # centers the title vertically and horizontally
    start_y = max(0, (term.height // 2) - (len(title) // 2) - 2)

    for i, line in enumerate(title):
        x = max(0, (term.width - len(line)) // 2)
        print(term.move_xy(x, start_y + i) + term.bold_cyan(line))


    footer = "Starting in 3 seconds..."
    footer_x = max(0, (term.width - len(footer)) // 2)
    print(term.move_xy(footer_x, start_y + len(title) + 3) + term.dim(footer))

    time.sleep(3)
    print(term.clear)


def main():
    term = Terminal()

    # show the welcome splash screen for 3 seconds
    show_welcome_screen(term)
    
    # ask the player for a pet name and set up all the starting stats
    name = input("What will be the name of your pet?: ")
    is_alive = True
    species = "Cyber-cat"
    age = 0
    health = 100
    hunger = 10
    thirst = 10
    energy = 10
    happiness = 10
    cleanliness = 10

    print(term.clear)

    # start up pygame's sound system so it can play .wav files
    pygame.mixer.init()
    
    # try to load each sound file, if it doesn't exist just set it to None
    # that way the game still works even without sound files
    try:
        sound_eat = pygame.mixer.Sound("eat.wav")
    except FileNotFoundError:
        sound_eat = None

    try:
        sound_play = pygame.mixer.Sound("play.wav")
    except FileNotFoundError:
        sound_play = None
        
    try:
        sound_drink = pygame.mixer.Sound("drink.wav")
    except FileNotFoundError:
        sound_drink = None
        
    try:
        sound_clean = pygame.mixer.Sound("clean.wav")
    except FileNotFoundError:
        sound_clean = None

    try:
        sound_notification = pygame.mixer.Sound("notification.wav")
    except FileNotFoundError:
        sound_notification = None

    try:
        sound_sick = pygame.mixer.Sound("sick.wav")
    except FileNotFoundError:
        sound_sick = None
        
    try:
        sound_death = pygame.mixer.Sound("death.wav")
    except FileNotFoundError:
        sound_death = None

    try:
        sound_cry1 = pygame.mixer.Sound("cry1.wav")
    except FileNotFoundError:
        sound_cry1 = None

    try:
        sound_cry2 = pygame.mixer.Sound("cry2.wav")
    except FileNotFoundError:
        sound_cry2 = None

    try:
        sound_cry3 = pygame.mixer.Sound("cry3.wav")
    except FileNotFoundError:
        sound_cry3 = None

    # make a list of cry sounds that actually loaded (not None)
    cries = [c for c in [sound_cry1, sound_cry2, sound_cry3] if c is not None]

    # these are the 3 ASCII art frames for the pet's idle animation
    # they cycle to make it look like the pet is moving
    pet_frames = [
        [
            r"   +-------+   ",
            r"  /| ^   ^ |\  ",
            r"   | \_T_/ |   ",
            r"   +-------+   ",
            r"   /_[===]_\   ",
            r"  ( /     \ )  "
        ],
        [
            r"   +-------+   ",
            r"  /| -   - |\  ",
            r"   | \_-_/ |   ",
            r"   +-------+   ",
            r"   /_[===]_\   ",
            r"   ( \___/ )   "
        ],
        [
            r"   +-------+   ",
            r"  /| >   < |\  ",
            r"   | \_w_/ |   ",
            r"   +-------+   ",
            r"   /_[===]_\   ",
            r"  ( \     / )  "
        ]
    ]

    # sick animation - 2 frames that alternate when health is low
    pet_sick_frames = [
        [
            r"   +-------+   ",
            r"  /| @   # |\  ",
            r"   | \_~_/ |   ",
            r"   +-------+   ",
            r"   /_[===]_\   ",
            r"   ( \___/ )   "
        ],
        [
            r"   +-------+   ",
            r"  /| #   @ |\  ",
            r"   | \_o_/ |   ",
            r"   +-------+   ",
            r"   /_[===]_\   ",
            r"   ( \___/ )   "
        ]
    ]

    # dead frame - shows a halo above the pet when it dies
    pet_dead_frame = [
        r"      ___      ",
        r"     (   )     ",
        r"      ~~~      ",
        r"   +-------+   ",
        r"  /| x   x |\  ",
        r"   | \___./ |   ",
        r"   +-------+   ",
        r"   /_[===]_\   ",
        r"    _\|_|/_    "
    ]

    # how many seconds between each game tick (3600 = 1 hour)
    TICK_DURATION = 10

    ticks = 0  # game ticks, used for stat decay and age
    animation_frame = 0  # separate counter just for animation, increments every second
    last_tick_time = time.time()  # tracks when the last game tick happened
    last_action_time = 0.0  # prevents sound spam by tracking when a sound last played

    # cbreak = read keys instantly without pressing enter, hidden_cursor = hide the blinking cursor
    with term.cbreak(), term.hidden_cursor():
        # main game loop - runs until the pet dies or the player quits
        while is_alive:
            now = datetime.datetime.now()
            current_time = now.strftime("%Y-%m-%d %H:%M:%S")

            # draw the UI - move_xy places text at specific x,y positions on screen
            # clear_eol clears the rest of the line so old text doesn't stick around
            print(term.move_xy(0, 0) + term.bold_cyan("PyGotchy"))
            print(term.move_xy(0, 1) + f"Time: {current_time} | Age: {age} ticks")
            
            print(term.move_xy(0, 3) + f"Name: {name} (Species: {species})" + term.clear_eol)
            # the '#' bars show stats visually, like a health bar in a game
            print(term.move_xy(0, 4) + f"Health:        [{'#' * (health//10):<10}] {health:>3}/100" + term.clear_eol)
            print(term.move_xy(0, 5) + f"Hunger:        [{'#' * hunger:<10}] {hunger}/10" + term.clear_eol)
            print(term.move_xy(0, 6) + f"Thirst:        [{'#' * thirst:<10}] {thirst}/10" + term.clear_eol)
            print(term.move_xy(0, 7) + f"Energy:        [{'#' * energy:<10}] {energy}/10" + term.clear_eol)
            print(term.move_xy(0, 8) + f"Happiness:     [{'#' * happiness:<10}] {happiness}/10" + term.clear_eol)
            print(term.move_xy(0, 9) + f"Cleanliness:   [{'#' * cleanliness:<10}] {cleanliness}/10" + term.clear_eol)

            # pick which pet art to show based on health
            if health <= 20 and health > 0:
                # sick - alternate between 2 sick frames
                current_sick = pet_sick_frames[animation_frame % 2]
                for i, line in enumerate(current_sick):
                    print(term.move_xy(40, 4 + i) + term.yellow(line) + term.clear_eol)
            elif health <= 0:
                # dead - show the dead frame with halo
                for i, line in enumerate(pet_dead_frame):
                    print(term.move_xy(40, 4 + i) + term.white(line) + term.clear_eol)
            else:
                # normal - cycle through 3 animation frames
                current_frame = pet_frames[animation_frame % 3]
                for i, line in enumerate(current_frame):
                    print(term.move_xy(40, 4 + i) + term.cyan(line) + term.clear_eol)

            print(term.move_xy(0, 10) + "Controls: [1] Feed  [2] Play  [3] Give water [4] Sleep  [5] Clean  [Q] Quit")
            
            # wait up to 1 second for a key press, if no key is pressed it returns ''
            key = term.inkey(timeout=1.0)
            current_action_time = time.time()

            # clear the action feedback line before showing new messages
            print(term.move_xy(0, 12) + term.clear_eol, end="")

            # handle player input - each key does a different action
            if key == '1':
                if hunger == 10:
                    print(term.move_xy(0, 12) + term.yellow(f"{name} is already full and doesn't want to eat anymore!"))
                else:
                    print(term.move_xy(0, 12) + term.green(f"You fed {name} a beezchurger!"))
                    print(term.move_xy(0, 14) + term.clear_eol)
                    if sound_eat and (current_action_time - last_action_time > 1.0):
                        sound_eat.play()
                        last_action_time = current_action_time
                    hunger = min(10, hunger + 1)
            elif key == '2':
                if happiness == 10:
                    print(term.move_xy(0, 12) + term.yellow(f"{name} doesn't want to play. They can't be any happier!"))
                else:
                    print(term.move_xy(0, 12) + term.green(f"You played ball with {name}!"))
                    print(term.move_xy(0, 14) + term.clear_eol)
                    if sound_play and (current_action_time - last_action_time > 1.0):
                        sound_play.play()
                        last_action_time = current_action_time
                    happiness = min(10, happiness + 1)
            elif key == '3':
                if thirst == 10:
                    print(term.move_xy(0, 12) + term.yellow(f"{name} is not thirsty anymore!"))
                else:
                    print(term.move_xy(0, 12) + term.green(f"You gave {name} something to drink!"))
                    print(term.move_xy(0, 14) + term.clear_eol)
                    if sound_drink and (current_action_time - last_action_time > 1.0):
                        sound_drink.play()
                        last_action_time = current_action_time
                    thirst = min(10, thirst + 2)
            elif key == '4':
                if energy == 10:
                    print(term.move_xy(0, 12) + term.yellow(f"{name} is not tired and doesn't want to sleep!"))
                else:
                    print(term.move_xy(0, 12) + term.green(f"You turned off the lights and {name} went to sleep!"))
                    print(term.move_xy(0, 14) + term.clear_eol)
                    if sound_play and (current_action_time - last_action_time > 1.0): 
                        sound_play.play()
                        last_action_time = current_action_time
                    energy = min(10, energy + 3)
            elif key == '5':
                if cleanliness == 10:
                    print(term.move_xy(0, 12) + term.yellow(f"{name} is already clean enough!"))
                else:
                    print(term.move_xy(0, 12) + term.green(f"You bathed {name}!"))
                    print(term.move_xy(0, 14) + term.clear_eol)
                    if sound_clean and (current_action_time - last_action_time > 1.0):
                        sound_clean.play()
                        last_action_time = current_action_time
                    cleanliness = min(10, cleanliness + 5)
            elif key == 'Q' or key == 'q':
                print(term.move_xy(0, 12) + term.yellow("Closing PyGotchy... Goodbye!"))
                time.sleep(3)
                is_alive = False

            # animation frame always increments every loop (every ~1 second)
            animation_frame += 1

            # check if enough real time has passed for a game tick
            current_loop_time = time.time()
            if current_loop_time - last_tick_time >= TICK_DURATION:
                last_tick_time = current_loop_time
                ticks += 1
                age = ticks // 30
                
                # 20% chance the pet cries randomly each tick
                if cries and random.randint(1, 100) <= 20:
                    random.choice(cries).play()
                
                # stats decay over time at different rates
                # lower number = decays faster (thirst every 3 ticks, happiness every 10)
                if ticks % 3 == 0:
                    thirst = max(0, thirst - 1)
                    if thirst == 5:
                        print(term.move_xy(0, 14) + term.magenta(f"{name} is getting thirsty!") + term.clear_eol)
                        if sound_notification:
                            sound_notification.play()
                        
                if ticks % 5 == 0:
                    hunger = max(0, hunger - 1)
                    if hunger == 5:
                        print(term.move_xy(0, 14) + term.magenta(f"{name} is getting hungry!") + term.clear_eol)
                        if sound_notification:
                            sound_notification.play()
                        
                if ticks % 7 == 0:
                    cleanliness = max(0, cleanliness - 1)
                    if cleanliness == 5:
                        print(term.move_xy(0, 14) + term.magenta(f"{name} is feeling dirty.") + term.clear_eol)
                        if sound_notification:
                            sound_notification.play()
                        
                if ticks % 8 == 0:
                    energy = max(0, energy - 1)
                    if energy == 5:
                        print(term.move_xy(0, 14) + term.magenta(f"{name} is feeling tired.") + term.clear_eol)
                        if sound_notification:
                            sound_notification.play()

                if ticks % 10 == 0:
                    happiness = max(0, happiness - 1)
                    if happiness == 5:
                        print(term.move_xy(0, 14) + term.magenta(f"{name} is feeling sad.") + term.clear_eol)
                        if sound_notification:
                            sound_notification.play()

                # every 5 ticks, check if any stat hit zero
                # if so, the pet loses health. if all stats are ok, it heals a little
                if ticks % 5 == 0:
                    if hunger == 0 or thirst == 0 or energy == 0 or cleanliness == 0 or happiness == 0:
                        prev_health = health
                        health = max(0, health - 10)
                        
                        # check if health just crossed below 50 or 20 to show warnings
                        if prev_health > 50 and health <= 50:
                            print(term.move_xy(0, 15) + term.bold_red(f"Warning: {name} is not feeling well. Take better care of them!") + term.clear_eol)
                            if sound_notification:
                                sound_notification.play()
                        elif prev_health > 20 and health <= 20:
                            print(term.move_xy(0, 15) + term.bold_red(f"CRITICAL: {name} is very sick!") + term.clear_eol)
                            if sound_sick:
                                sound_sick.play()
                    else:
                        # all stats are fine, so the pet heals a little bit
                        health = min(100, health + 2)
                        if health > 50:
                            print(term.move_xy(0, 15) + term.clear_eol)
            
            # check if the pet just died
            if health == 0:
                is_alive = False
                if sound_death:
                    sound_death.play()
                # Clear pet art area and draw dead frame    
                for i in range(10):
                    print(term.move_xy(40, 4 + i) + term.clear_eol)
                for i, line in enumerate(pet_dead_frame):
                    print(term.move_xy(40, 4 + i) + term.white(line) + term.clear_eol)
                print(term.move_xy(0, 12) + term.clear_eol)
                print(term.move_xy(0, 13) + term.red(f"Oh no! {name} has passed away!") + term.clear_eol)
                print(term.move_xy(0, 14) + term.bold_red("GAME OVER") + term.clear_eol)
                print(term.move_xy(0, 15) + "Press any key to exit..." + term.clear_eol)
                term.inkey()

if __name__ == "__main__":
    main()