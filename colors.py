# ═══════════════════════════════════════════════════════════════
#  BASIC COLORS
# ═══════════════════════════════════════════════════════════════
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY_LIGHT = (240, 240, 245)
GRAY = (200, 200, 200)
GRAY_DARK = (100, 100, 100)

# ═══════════════════════════════════════════════════════════════
#  BACKGROUND COLORS
# ═══════════════════════════════════════════════════════════════
BG_LIGHT = (245, 225, 230)      
BG_DARK = (235, 215, 220)       

# ═══════════════════════════════════════════════════════════════
#  TITLE COLORS (WORD SCRAMBLE text)
# ═══════════════════════════════════════════════════════════════
TITLE_PINK = (210, 150, 165)    # Pink untuk "WORD SCRAMBLE"
TITLE_SHADOW = (180, 130, 145)  # Shadow untuk title

# ═══════════════════════════════════════════════════════════════
#  BUTTON COLORS
# ═══════════════════════════════════════════════════════════════
# 1 Player & 2 Players buttons
PLAYER_BTN_BG = (0, 0, 0)           # Black background
PLAYER_BTN_CORAL = (255, 140, 140)  # Coral/pink untuk button text area
PLAYER_BTN_TEXT = (255, 255, 255)   # White text

# Number badges (1 and 2)
BADGE_RED = (220, 60, 80)           # Red untuk badge "1"
BADGE_BLUE = (100, 180, 220)        # Blue untuk badge "2"

# How to Play button
YELLOW_BTN = (255, 210, 90)         # Yellow button
YELLOW_BTN_TEXT = (255, 255, 255)   # White text

# Exit button
ORANGE_BTN = (255, 160, 110)        # Orange button
ORANGE_BTN_TEXT = (255, 255, 255)   # White text

# ═══════════════════════════════════════════════════════════════
#  GAME SCREEN COLORS
# ═══════════════════════════════════════════════════════════════
PANEL_BG = (255, 250, 245)          # Cream/white untuk panel
TILE_YELLOW = (255, 220, 100)       # Yellow untuk letter tiles
TILE_BORDER = (230, 190, 80)        # Darker yellow untuk border

SLOT_BG = (255, 255, 255)           # White untuk answer slots
SLOT_BORDER_EMPTY = (220, 220, 225) # Gray border bila kosong
SLOT_BORDER_FILLED = (255, 140, 140) # Pink border bila ada huruf

# Correct/Wrong colors
CORRECT_GREEN = (120, 200, 140)     # Green bila betul
WRONG_RED = (255, 120, 120)         # Red bila salah

# ═══════════════════════════════════════════════════════════════
#  DECORATIVE ELEMENTS
# ═══════════════════════════════════════════════════════════════
SQUARE_LIGHT = (240, 220, 225)      # Light squares around title
SQUARE_PINK = (220, 170, 185)       # Pink squares around title
SQUARE_CREAM = (250, 240, 235)      # Cream squares around title

# ═══════════════════════════════════════════════════════════════
#  HELPER FUNCTIONS (optional - untuk gradient etc)
# ═══════════════════════════════════════════════════════════════
def get_gradient_color(start_color, end_color, ratio):
    """
    Get color between start and end based on ratio (0.0 to 1.0)
    """
    r = int(start_color[0] * (1-ratio) + end_color[0] * ratio)
    g = int(start_color[1] * (1-ratio) + end_color[1] * ratio)
    b = int(start_color[2] * (1-ratio) + end_color[2] * ratio)
    return (r, g, b)