# ═══════════════════════════════════════════════════════════════
#  WINDOW SETTINGS
# ═══════════════════════════════════════════════════════════════
SCREEN_WIDTH = 390      # Lebar window (based on design)
SCREEN_HEIGHT = 844     # Tinggi window (iPhone size)
FPS = 60                # Frame per second
WINDOW_TITLE = "Word Scramble"

# ═══════════════════════════════════════════════════════════════
#  GAME SETTINGS
# ═══════════════════════════════════════════════════════════════
TOTAL_ROUNDS = 10       # Berapa rounds per game
TIME_PER_WORD = 30      # Seconds untuk setiap word
COINS_CORRECT = 50      # Coins dapat bila betul
COINS_HINT = -10        # Coins hilang bila guna hint
STARTING_COINS = 0      # Coins bila start game

# ═══════════════════════════════════════════════════════════════
#  SPLASH SCREEN LAYOUT (based on design image)
# ═══════════════════════════════════════════════════════════════
# Title "WORD SCRAMBLE" position
TITLE_Y = 150           # Y position untuk title

# Decorative squares around title
SQUARE_SIZE = 45        # Size of decorative squares
SQUARE_POSITIONS = [
    (80, 50), (140, 30), (210, 40), (280, 35),   # Top squares
    (30, 90), (320, 80),                          # Side squares
]

# Button settings
BTN_WIDTH = 260         # Lebar button
BTN_HEIGHT = 70         # Tinggi button
BTN_RADIUS = 35         # Rounded corner radius

# 1 Player button
BTN_1PLAYER_X = (SCREEN_WIDTH - BTN_WIDTH) // 2
BTN_1PLAYER_Y = 280

# 2 Players button  
BTN_2PLAYER_X = (SCREEN_WIDTH - BTN_WIDTH) // 2
BTN_2PLAYER_Y = 420

# How to Play button
BTN_HOWTO_X = (SCREEN_WIDTH - BTN_WIDTH) // 2
BTN_HOWTO_Y = 590

# Exit button
BTN_EXIT_X = (SCREEN_WIDTH - BTN_WIDTH) // 2
BTN_EXIT_Y = 680

# Number badge settings
BADGE_SIZE = 50         # Size of "1" and "2" badges
BADGE_OFFSET_Y = -20    # How far above button

# ═══════════════════════════════════════════════════════════════
#  GAME SCREEN LAYOUT
# ═══════════════════════════════════════════════════════════════
# Top panel (score, round, timer)
TOP_PANEL_HEIGHT = 100

# Game panel
GAME_PANEL_X = 20
GAME_PANEL_Y = 110
GAME_PANEL_WIDTH = SCREEN_WIDTH - 40
GAME_PANEL_HEIGHT = 600

# Answer slots
SLOT_SIZE = 55
SLOT_Y = 250            # Y position untuk answer slots

# Letter tiles
TILE_SIZE = 55
TILE_Y = 380            # Y position untuk scrambled tiles

# Buttons area
SHUFFLE_BTN_Y = 490
SUBMIT_BTN_Y = 570

# ═══════════════════════════════════════════════════════════════
#  FONT SIZES
# ═══════════════════════════════════════════════════════════════
FONT_SIZE_HUGE = 64     # Title "WORD SCRAMBLE"
FONT_SIZE_TITLE = 48    # Section titles
FONT_SIZE_LARGE = 36    # Letters in tiles
FONT_SIZE_MEDIUM = 28   # Button text
FONT_SIZE_NORMAL = 24   # Body text
FONT_SIZE_SMALL = 20    # Small labels
FONT_SIZE_TINY = 16     # Very small text