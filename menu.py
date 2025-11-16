import pygame
import sys
import threading

network = None

pygame.init()

# --- Window setup ---
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Main Menu")

# --- Colors ---
BG_COLOR = (240, 245, 255)
BUTTON_COLOR = (120, 180, 255)
BUTTON_HOVER = (100, 160, 240)
TEXT_COLOR = (20, 20, 20)
DISABLED_COLOR = (200, 200, 200)
TITLE_COLOR = (40, 70, 140)

# --- Fonts ---
title_font = pygame.font.SysFont("Arial", 60, bold=True)
button_font = pygame.font.SysFont("Arial", 28, bold=True)
info_font = pygame.font.SysFont("Arial", 22)

# --- Settings ---
settings = {
    "sfx": True,
    "music": True,
}

# --- Menu State ---
menu_state = "main"  # "main", "settings", "howto", "mode_select", "difficulty_select", "symbol_select"
game_in_progress = False
connected = False

# --- Global Variable to track chosen symbol for AI mode ---
selected_mode = None
selected_symbol_for_game = "X"


# --- Utility Functions ---
def draw_text_center(text, font, color, surface, y):
    text_obj = font.render(text, True, color)
    rect = text_obj.get_rect(center=(WIDTH // 2, y))
    surface.blit(text_obj, rect)
    return rect


def draw_button(text, y, enabled=True):
    mouse = pygame.mouse.get_pos()
    button_rect = pygame.Rect(WIDTH // 2 - 150, y, 300, 60)

    color = DISABLED_COLOR if not enabled else (
        BUTTON_HOVER if button_rect.collidepoint(mouse) else BUTTON_COLOR
    )

    pygame.draw.rect(screen, color, button_rect, border_radius=10)
    text_color = (150, 150, 150) if not enabled else TEXT_COLOR
    label = button_font.render(text, True, text_color)
    screen.blit(label, label.get_rect(center=button_rect.center))
    return button_rect


def difficulty_menu():
    """Choose difficulty after selecting 'Player vs Computer'."""
    screen.fill(BG_COLOR)
    draw_text_center("Select Difficulty", title_font, TITLE_COLOR, screen, 120)

    easy_btn = draw_button("Easy", 240)
    normal_btn = draw_button("Normal", 320)
    hard_btn = draw_button("Hard", 400)
    back_btn = draw_button("Back", 500)

    return {
        "easy": easy_btn,
        "normal": normal_btn,
        "hard": hard_btn,
        "back": back_btn
    }


# --- Screens ---
def main_menu():
    screen.fill(BG_COLOR)
    draw_text_center("Five in a Row", title_font, TITLE_COLOR, screen, 100)

    continue_btn = draw_button("Continue", 200, enabled=game_in_progress)
    new_game_btn = draw_button("New Game", 280)
    settings_btn = draw_button("Settings", 360)
    howto_btn = draw_button("How to Play", 440)
    exit_btn = draw_button("Exit", 520)

    return {
        "continue": continue_btn,
        "new": new_game_btn,
        "settings": settings_btn,
        "howto": howto_btn,
        "exit": exit_btn
    }


def mode_select_menu():
    """Mode selection popup after pressing New Game"""
    screen.fill(BG_COLOR)
    draw_text_center("Select Game Mode", title_font, TITLE_COLOR, screen, 120)

    pvp_btn = draw_button("Player vs Player (Local)", 260)
    ai_btn = draw_button("Player vs Computer", 340)
    online_btn = draw_button("Online Multiplayer", 420)
    back_btn = draw_button("Back", 520)

    return {
        "pvp": pvp_btn,
        "ai": ai_btn,
        "online": online_btn,
        "back": back_btn
    }

def multiplayer_menu():
    """Choose to host or join a match"""
    screen.fill(BG_COLOR)
    draw_text_center("Multiplayer Setup", title_font, TITLE_COLOR, screen, 120)

    host_btn = draw_button("Host a Game", 260)
    join_btn = draw_button("Join a Game", 340)
    back_btn = draw_button("Back", 460)

    return {
        "host": host_btn,
        "join": join_btn,
        "back": back_btn
    }

def enter_address():
    """Enter the IP address of the host to join"""
    ip_address = ""
    input_active = True
    clock = pygame.time.Clock()

    join_btn = draw_button("Join Game", 260)
    back_btn = draw_button("Back", 340)
    input_rect = pygame.Rect(150, 180, 300, 50)
    color_active = (20, 20, 20)
    color_inactive = (20, 20, 20)
    input_color = color_active

    while True:
        screen.fill(BG_COLOR)
        draw_text_center("Joining a Game", title_font, TITLE_COLOR, screen, 120)

        # Draw input box
        input_color = color_active if input_active else color_inactive
        pygame.draw.rect(screen, input_color, input_rect, 2)
        txt_surface = pygame.font.Font(None, 40).render(ip_address, True, (20, 20, 20))
        screen.blit(txt_surface, (input_rect.x + 5, input_rect.y + 10))

        # Draw buttons
        draw_button("Join Game", 260)
        draw_button("Back", 340)

        pygame.display.flip()
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if input_rect.collidepoint(event.pos):
                    input_active = True
                else:
                    input_active = False
                if join_btn.collidepoint(event.pos):
                    return {"join": True, "back": False, "ip": ip_address}
                elif back_btn.collidepoint(event.pos):
                    return {"join": False, "back": True, "ip": ip_address}
            elif event.type == pygame.KEYDOWN and input_active:
                if event.key == pygame.K_RETURN:
                    return {"join": True, "back": False, "ip": ip_address}
                elif event.key == pygame.K_BACKSPACE:
                    ip_address = ip_address[:-1]
                else:
                    ip_address += event.unicode


def lobby_screen(is_host, connected):
    """Simple lobby screen"""
    screen.fill(BG_COLOR)
    role_text = "Hosting lobby..." if is_host else "Waiting to join lobby..."
    draw_text_center(role_text, title_font, TITLE_COLOR, screen, 120)
    draw_text_center("Waiting for other player...", info_font, TEXT_COLOR, screen, 200)

    start_btn = draw_button("Start Game", 400, enabled=connected) if is_host else None
    back_btn = draw_button("Cancel", 500)

    return {
        "start": start_btn,
        "back": back_btn
    }

# --- New Screen: Symbol Selection ---
def symbol_select_menu():
    """Choose which symbol ('X' or 'O') the human player will use."""
    screen.fill(BG_COLOR)
    draw_text_center("Choose Your Symbol", title_font, TITLE_COLOR, screen, 120)
    draw_text_center("(X goes first, O goes second)", info_font, TEXT_COLOR, screen, 180)

    x_btn = draw_button("Play as X (Go First)", 280)
    o_btn = draw_button("Play as O (Go Second)", 360)
    back_btn = draw_button("Back", 500)

    return {
        "x": x_btn,
        "o": o_btn,
        "back": back_btn
    }


def settings_menu():
    screen.fill(BG_COLOR)
    draw_text_center("Settings", title_font, TITLE_COLOR, screen, 100)

    sfx_text = f"SFX: {'ON' if settings['sfx'] else 'OFF'}"
    music_text = f"Music: {'ON' if settings['music'] else 'OFF'}"

    sfx_btn = draw_button(sfx_text, 240)
    music_btn = draw_button(music_text, 320)
    back_btn = draw_button("Back", 460)

    return {
        "sfx": sfx_btn,
        "music": music_btn,
        "back": back_btn
    }


def how_to_play_menu():
    screen.fill(BG_COLOR)
    draw_text_center("How to Play", title_font, TITLE_COLOR, screen, 80)

    lines = [
        "1. The game is played on a 15x15 grid.",
        "2. Players take turns placing X or O.",
        "3. The first to get 5 in a row (horizontally, vertically, or diagonally)",
        "   wins the game.",
        "4. Use the mouse to click and place your symbol.",
        "5. You can restart or exit from the top buttons.",
    ]

    y = 180
    for line in lines:
        draw_text_center(line, info_font, TEXT_COLOR, screen, y)
        y += 40

    back_btn = draw_button("Back", 520)
    return {"back": back_btn}


# --- Main Menu Loop ---
def run_menu(in_progress=False, connected=False):
    from client import Network
    global menu_state, game_in_progress, selected_mode, selected_symbol_for_game, network
    game_in_progress = in_progress
    is_hosting = False
    host_ip = None
    clock = pygame.time.Clock()

    while True:
        screen.fill(BG_COLOR)

        # --- Draw current screen ---
        if menu_state == "main":
            buttons = main_menu()
        elif menu_state == "settings":
            buttons = settings_menu()
        elif menu_state == "howto":
            buttons = how_to_play_menu()
        elif menu_state == "mode_select":
            buttons = mode_select_menu()
        elif menu_state == "symbol_select":
            buttons = symbol_select_menu()
        elif menu_state == "difficulty_select":
            buttons = difficulty_menu()
        elif menu_state == "multiplayer_select":
            buttons = multiplayer_menu()
        elif menu_state == "lobby":
            buttons = lobby_screen(is_hosting, connected)

        # --- Handle Events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                if menu_state == "main":
                    if buttons["continue"].collidepoint(event.pos) and game_in_progress:
                        return "continue"
                    elif buttons["new"].collidepoint(event.pos):
                        menu_state = "mode_select"
                    # ... (rest of main menu logic)
                    elif buttons["settings"].collidepoint(event.pos):
                        menu_state = "settings"
                    elif buttons["howto"].collidepoint(event.pos):
                        menu_state = "howto"
                    elif buttons["exit"].collidepoint(event.pos):
                        pygame.quit()
                        sys.exit()

                elif menu_state == "settings":
                    # ... (settings logic)
                    if buttons["sfx"].collidepoint(event.pos):
                        settings["sfx"] = not settings["sfx"]
                    elif buttons["music"].collidepoint(event.pos):
                        settings["music"] = not settings["music"]
                    elif buttons["back"].collidepoint(event.pos):
                        menu_state = "main"

                elif menu_state == "howto":
                    if buttons["back"].collidepoint(event.pos):
                        menu_state = "main"

                elif menu_state == "mode_select":
                    if buttons["pvp"].collidepoint(event.pos):
                        selected_mode = "pvp"
                        menu_state = "symbol_select" # Go to symbol select for PvP
                    elif buttons["ai"].collidepoint(event.pos):
                        selected_mode = "ai"
                        menu_state = "symbol_select" # Go to symbol select for AI
                    elif buttons["online"].collidepoint(event.pos):
                        menu_state = "multiplayer_select"
                    elif buttons["back"].collidepoint(event.pos):
                        menu_state = "main"

                elif menu_state == "symbol_select":
                    if buttons["x"].collidepoint(event.pos):
                        selected_symbol_for_game = "X"
                        if selected_mode == "pvp":
                            return ("pvp", "X"), settings
                        elif selected_mode == "ai":
                            menu_state = "difficulty_select" # Next for AI
                    elif buttons["o"].collidepoint(event.pos):
                        selected_symbol_for_game = "O"
                        if selected_mode == "pvp":
                            return ("pvp", "O"), settings
                        elif selected_mode == "ai":
                            menu_state = "difficulty_select" # Next for AI
                    elif buttons["back"].collidepoint(event.pos):
                        menu_state = "mode_select"

                elif menu_state == "difficulty_select":
                    # Return (mode, symbol, difficulty)
                    difficulty = -1
                    if buttons["easy"].collidepoint(event.pos):
                        difficulty = 0
                    elif buttons["normal"].collidepoint(event.pos):
                        difficulty = 1
                    elif buttons["hard"].collidepoint(event.pos):
                        difficulty = 2

                    if difficulty != -1:
                        # Return mode, the human player's chosen symbol, and difficulty level
                        return ("ai", selected_symbol_for_game, difficulty), settings
                    elif buttons["back"].collidepoint(event.pos):
                        menu_state = "symbol_select"

                elif menu_state == "multiplayer_select":
                    if buttons["host"].collidepoint(event.pos):
                        if not network:
                            network = Network(port=5555, host=True)
                            threading.Thread(target=network.start_host, daemon=True).start()
                        print("Game hosted... waiting for client to join.")

                        #known issue: missing host lobby wait screen
                        #currently the game freezes when it's waiting for a joiner

                        while not network.running:
                            pass  # or show waiting text in GUI
                        connected = True
                        is_hosting = True
                        print("Is connected: ", connected)
                        menu_state = "lobby"
                    elif buttons["join"].collidepoint(event.pos):
                        is_hosting = False

                        #prompt the user to enter the host IP address
                        result = enter_address()  # Open GUI input screen
                        if result["back"]:
                            menu_state = "multiplayer_select"
                        else:
                            host_ip = result["ip"]
                            if not network:
                                network = Network(server_ip=host_ip, host=False)
                                threading.Thread(target=network.connect, daemon=True).start()
                            print(f"Connecting to host at {host_ip}...")
                            while not network.running:
                                pass  # or show connecting text in GUI
                            connected = True
                            print("Connected to host!")
                        menu_state = "lobby"
                    elif buttons["back"].collidepoint(event.pos):
                        menu_state = "mode_select"

                elif menu_state == "lobby":
                    #critical bug:
                    # when host clicks start, the game doesn't autommatically start for the joiner
                    # rather the joiner must click to start too
                    
                    #critical bug #2:
                    #if the player clicks on the screen after disconnecting
                    #the game still returns multiplayer, join, network
                    #causing the game to go into an infinite loop
                    if buttons["start"] and buttons["start"].collidepoint(event.pos) and is_hosting:
                        return ("multiplayer", "host", network), settings
                    elif buttons["back"].collidepoint(event.pos):
                        if network:
                            network.close()
                            network = None
                        menu_state = "multiplayer_select"
                    else:
                        """Wait for the host to send data to start the game"""
                        if not connected:
                            continue # do nothing to avoid infinite loop
                        return ("multiplayer", "join", network), settings
                            
                    

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    result = run_menu(in_progress=True)
    print("Menu selection:", result)
