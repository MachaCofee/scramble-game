"""
═══════════════════════════════════════════════════════════════
        WORD SCRAMBLE - Beautiful Modern Design
═══════════════════════════════════════════════════════════════

CUSTOM BACKGROUNDS:
  Put bg_menu.png and bg_game.png in the same folder (optional)
"""

import pygame
import sys
import random
import time
import os
import math

# ═══════════════════════════════════════════════════════════════
#  INITIALIZATION
# ═══════════════════════════════════════════════════════════════
pygame.init()
SCREEN_W, SCREEN_H = 450, 800
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Word Scramble")
clock = pygame.time.Clock()
FPS = 60

# ═══════════════════════════════════════════════════════════════
#  COLORS - Pink Theme
# ═══════════════════════════════════════════════════════════════
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PINK_LIGHT = (255, 182, 193)
PINK = (255, 150, 180)
PINK_DARK = (255, 120, 160)
CORAL = (255, 127, 127)
YELLOW = (255, 220, 100)
YELLOW_DARK = (255, 200, 80)
GREEN = (100, 220, 140)
GREEN_DARK = (80, 200, 120)
BLUE = (100, 180, 255)
ORANGE = (255, 160, 100)
CREAM = (250, 245, 240)
GRAY_LIGHT = (240, 240, 245)

# ═══════════════════════════════════════════════════════════════
#  FONTS
# ═══════════════════════════════════════════════════════════════
def get_font(size, bold=False):
    try:
        return pygame.font.SysFont('arial', size, bold=bold)
    except:
        return pygame.font.Font(None, size)

FONT_HUGE = get_font(64, True)
FONT_TITLE = get_font(42, True)
FONT_LARGE = get_font(36, True)
FONT_MEDIUM = get_font(28, True)
FONT_NORMAL = get_font(24)
FONT_SMALL = get_font(20)
FONT_TINY = get_font(16)

# ═══════════════════════════════════════════════════════════════
#  WORD BANK
# ═══════════════════════════════════════════════════════════════
WORDS = [
    {"word": "ANIMAL", "hint": "Living creature"},
    {"word": "PYTHON", "hint": "Programming language"},
    {"word": "COFFEE", "hint": "Morning drink"},
    {"word": "LAPTOP", "hint": "Portable computer"},
    {"word": "GUITAR", "hint": "Musical instrument"},
    {"word": "CAMERA", "hint": "Takes photos"},
    {"word": "FLOWER", "hint": "Garden plant"},
    {"word": "ROCKET", "hint": "Space vehicle"},
    {"word": "PLANET", "hint": "Celestial body"},
    {"word": "CASTLE", "hint": "Medieval fortress"},
    {"word": "DRAGON", "hint": "Mythical creature"},
    {"word": "FOREST", "hint": "Many trees"},
    {"word": "BRIDGE", "hint": "Crosses water"},
    {"word": "WIZARD", "hint": "Magic user"},
    {"word": "PIRATE", "hint": "Sea robber"},
    {"word": "DESERT", "hint": "Sandy land"},
    {"word": "JUNGLE", "hint": "Tropical forest"},
    {"word": "ISLAND", "hint": "Land in water"},
    {"word": "MUSEUM", "hint": "Art collection"},
    {"word": "PUZZLE", "hint": "Brain teaser"},
]

# ═══════════════════════════════════════════════════════════════
#  SETTINGS
# ═══════════════════════════════════════════════════════════════
ROUNDS_PER_GAME = 10
TIME_PER_WORD = 30
COINS_CORRECT = 50
COINS_HINT = -10

# ═══════════════════════════════════════════════════════════════
#  UTILITIES
# ═══════════════════════════════════════════════════════════════
def load_bg(name):
    for ext in ['.png', '.jpg', '.jpeg']:
        path = name + ext
        if os.path.exists(path):
            try:
                img = pygame.image.load(path).convert()
                return pygame.transform.scale(img, (SCREEN_W, SCREEN_H))
            except:
                pass
    return None

def scramble_word(word):
    letters = list(word)
    for _ in range(100):
        random.shuffle(letters)
        if ''.join(letters) != word:
            return ''.join(letters)
    return ''.join(letters)

def draw_text(surface, text, font, color, x, y, center=True):
    surf = font.render(str(text), True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(surf, rect)
    return rect

def draw_gradient_rect(surface, rect, color1, color2):
    """Draw vertical gradient"""
    for i in range(rect.height):
        ratio = i / rect.height
        r = int(color1[0] * (1-ratio) + color2[0] * ratio)
        g = int(color1[1] * (1-ratio) + color2[1] * ratio)
        b = int(color1[2] * (1-ratio) + color2[2] * ratio)
        pygame.draw.line(surface, (r, g, b), 
                        (rect.x, rect.y + i), 
                        (rect.x + rect.width, rect.y + i))

def draw_rounded_rect(surface, color, rect, radius=20):
    pygame.draw.rect(surface, color, rect, border_radius=radius)

def draw_shadow_rect(surface, color, rect, radius=20, shadow_offset=6):
    """Draw rounded rect with shadow"""
    shadow = pygame.Rect(rect.x + shadow_offset, rect.y + shadow_offset, 
                         rect.width, rect.height)
    s = pygame.Surface((shadow.width, shadow.height), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 60), (0, 0, shadow.width, shadow.height), 
                     border_radius=radius)
    surface.blit(s, shadow.topleft)
    draw_rounded_rect(surface, color, rect, radius)

def draw_coin(surface, x, y, size=30):
    """Draw coin icon"""
    pygame.draw.circle(surface, YELLOW, (x, y), size)
    pygame.draw.circle(surface, YELLOW_DARK, (x, y), size, 3)
    draw_text(surface, "C", FONT_SMALL, YELLOW_DARK, x, y)

# ═══════════════════════════════════════════════════════════════
#  BUTTON CLASS
# ═══════════════════════════════════════════════════════════════
class Button:
    def __init__(self, x, y, w, h, text, color1, color2, text_color=WHITE, icon=""):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color1 = color1
        self.color2 = color2
        self.text_color = text_color
        self.icon = icon
        self.is_hovered = False
        
    def draw(self, surface):
        # Gradient background
        temp = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        draw_gradient_rect(temp, pygame.Rect(0, 0, self.rect.width, self.rect.height),
                          self.color1, self.color2)
        
        # Create rounded mask
        mask = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), 
                        (0, 0, self.rect.width, self.rect.height), 
                        border_radius=25)
        temp.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        
        # Shadow
        shadow = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 40), 
                        (0, 0, self.rect.width, self.rect.height), 
                        border_radius=25)
        surface.blit(shadow, (self.rect.x + 4, self.rect.y + 4))
        
        # Button
        surface.blit(temp, self.rect.topleft)
        
        # Text with icon
        full_text = self.icon + " " + self.text if self.icon else self.text
        draw_text(surface, full_text, FONT_MEDIUM, self.text_color,
                 self.rect.centerx, self.rect.centery)
    
    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and 
                event.button == 1 and self.is_hovered)

# ═══════════════════════════════════════════════════════════════
#  LETTER TILE
# ═══════════════════════════════════════════════════════════════
class LetterTile:
    def __init__(self, letter, x, y):
        self.letter = letter
        self.x = x
        self.y = y
        self.size = 55
        self.rect = pygame.Rect(x - self.size//2, y - self.size//2, 
                                self.size, self.size)
        self.is_selected = False
        self.is_hovered = False
        
    def draw(self, surface):
        if self.is_selected:
            color = GRAY_LIGHT
            text_color = (200, 200, 200)
        elif self.is_hovered:
            color = YELLOW
            text_color = BLACK
        else:
            color = YELLOW
            text_color = BLACK
        
        # Shadow
        shadow = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 50), 
                        (0, 0, self.size, self.size), border_radius=12)
        surface.blit(shadow, (self.rect.x + 3, self.rect.y + 3))
        
        # Tile
        draw_rounded_rect(surface, color, self.rect, 12)
        pygame.draw.rect(surface, YELLOW_DARK, self.rect, 2, border_radius=12)
        
        # Letter
        draw_text(surface, self.letter, FONT_LARGE, text_color,
                 self.rect.centerx, self.rect.centery)
    
    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def is_clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

# ═══════════════════════════════════════════════════════════════
#  ANSWER SLOT
# ═══════════════════════════════════════════════════════════════
class AnswerSlot:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 55
        self.rect = pygame.Rect(x - self.size//2, y - self.size//2,
                               self.size, self.size)
        self.letter = None
        self.is_correct = None
        
    def draw(self, surface):
        if self.is_correct is True:
            color = GREEN
            border = GREEN_DARK
        elif self.is_correct is False:
            color = CORAL
            border = (220, 80, 80)
        elif self.letter:
            color = WHITE
            border = PINK
        else:
            color = WHITE
            border = GRAY_LIGHT
        
        # Shadow
        shadow = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 50), 
                        (0, 0, self.size, self.size), border_radius=12)
        surface.blit(shadow, (self.rect.x + 3, self.rect.y + 3))
        
        # Slot
        draw_rounded_rect(surface, color, self.rect, 12)
        pygame.draw.rect(surface, border, self.rect, 3, border_radius=12)
        
        # Letter or underscore
        if self.letter:
            text_color = WHITE if self.is_correct is not None else BLACK
            draw_text(surface, self.letter, FONT_LARGE, text_color,
                     self.rect.centerx, self.rect.centery)
        else:
            draw_text(surface, "_", FONT_LARGE, GRAY_LIGHT,
                     self.rect.centerx, self.rect.centery)
    
    def is_clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

# ═══════════════════════════════════════════════════════════════
#  PARTICLE
# ═══════════════════════════════════════════════════════════════
class Particle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-8, -2)
        self.color = random.choice([PINK, YELLOW, GREEN, BLUE, ORANGE])
        self.size = random.randint(4, 10)
        self.life = 1.0
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.3
        self.life -= 0.02
        return self.life > 0
    
    def draw(self, surface):
        alpha = int(self.life * 255)
        s = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (self.size, self.size), self.size)
        surface.blit(s, (int(self.x)-self.size, int(self.y)-self.size))

# ═══════════════════════════════════════════════════════════════
#  SPLASH SCREEN
# ═══════════════════════════════════════════════════════════════
class SplashScreen:
    def __init__(self):
        self.bg = load_bg('bg_splash')
        self.buttons = [
            Button(SCREEN_W//2 - 125, 380, 250, 70, "1 PLAYER", BLACK, (50, 50, 50), CORAL, ""),
            Button(SCREEN_W//2 - 125, 470, 250, 70, "2 PLAYERS", BLACK, (50, 50, 50), CORAL, ""),
            Button(SCREEN_W//2 - 125, 560, 250, 70, "HOW TO PLAY", YELLOW, YELLOW_DARK, BLACK, ""),
            Button(SCREEN_W//2 - 125, 650, 250, 70, "EXIT", ORANGE, (255, 130, 80), WHITE, ""),
        ]
        self.next_screen = None
        self.time = 0
        
    def handle_event(self, event):
        if self.buttons[0].is_clicked(event):
            self.next_screen = "game"
        elif self.buttons[1].is_clicked(event):
            self.next_screen = "game2"
        elif self.buttons[2].is_clicked(event):
            self.next_screen = "howto"
        elif self.buttons[3].is_clicked(event):
            pygame.quit()
            sys.exit()
    
    def update(self):
        self.time += 1
        mouse_pos = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.update(mouse_pos)
    
    def draw(self):
        if self.bg:
            screen.blit(self.bg, (0, 0))
        else:
            # Gradient background
            draw_gradient_rect(screen, pygame.Rect(0, 0, SCREEN_W, SCREEN_H),
                             CREAM, PINK_LIGHT)
        
        # Title with floating effect
        title_y = 180 + math.sin(self.time * 0.05) * 8
        
        # Title shadow
        draw_text(screen, "WORD", FONT_HUGE, (200, 150, 170), 
                 SCREEN_W//2 + 3, title_y - 30 + 3)
        draw_text(screen, "SCRAMBLE", FONT_HUGE, (200, 150, 170), 
                 SCREEN_W//2 + 3, title_y + 30 + 3)
        
        # Title
        draw_text(screen, "WORD", FONT_HUGE, PINK_DARK, 
                 SCREEN_W//2, title_y - 30)
        draw_text(screen, "SCRAMBLE", FONT_HUGE, PINK_DARK, 
                 SCREEN_W//2, title_y + 30)
        
        # Decorative squares floating
        for i in range(4):
            angle = self.time * 0.02 + i * 1.57
            x = SCREEN_W//2 + math.cos(angle) * 130
            y = 200 + math.sin(angle) * 80
            size = 30
            rect = pygame.Rect(x - size//2, y - size//2, size, size)
            color = [PINK_LIGHT, YELLOW, CREAM, CORAL][i]
            draw_rounded_rect(screen, color, rect, 8)
        
        for btn in self.buttons:
            btn.draw(screen)

# ═══════════════════════════════════════════════════════════════
#  HOW TO PLAY
# ═══════════════════════════════════════════════════════════════
class HowToScreen:
    def __init__(self):
        self.bg = load_bg('bg_menu')
        self.back_btn = Button(20, 30, 100, 50, "BACK", PINK, PINK_DARK, WHITE, "←")
        self.next_screen = None
        
    def handle_event(self, event):
        if self.back_btn.is_clicked(event):
            self.next_screen = "splash"
    
    def update(self):
        self.back_btn.update(pygame.mouse.get_pos())
    
    def draw(self):
        draw_gradient_rect(screen, pygame.Rect(0, 0, SCREEN_W, SCREEN_H),
                         CREAM, PINK_LIGHT)
        
        # Panel
        panel = pygame.Rect(30, 100, SCREEN_W-60, 650)
        draw_shadow_rect(screen, WHITE, panel, 20)
        
        draw_text(screen, "HOW TO PLAY", FONT_TITLE, PINK_DARK, SCREEN_W//2, 140)
        
        instructions = [
            "🎯 Unscramble the word",
            "⏱️ 30 seconds per word",
            "🖱️ Click tiles to select",
            "📝 Click slots to place",
            "💡 Hint button (-10 coins)",
            "✓ Complete 10 rounds",
            "🪙 Earn 50 coins per word",
        ]
        
        y = 200
        for inst in instructions:
            draw_text(screen, inst, FONT_NORMAL, BLACK, SCREEN_W//2, y)
            y += 55
        
        self.back_btn.draw(screen)

# ═══════════════════════════════════════════════════════════════
#  GAME SCREEN
# ═══════════════════════════════════════════════════════════════
class GameScreen:
    def __init__(self):
        self.bg = load_bg('bg_game')
        self.coins = 0
        self.round = 0
        self.words_used = []
        self.particles = []
        self.message = ""
        self.message_timer = 0
        self.hint_shown = False
        self.next_screen = None
        
        # Buttons
        self.shuffle_btn = Button(SCREEN_W//2 - 100, 525, 200, 55, "SHUFFLE", GREEN, GREEN_DARK, WHITE, "🔄")
        self.submit_btn = Button(SCREEN_W//2 - 100, 595, 200, 55, "SUBMIT", GREEN, GREEN_DARK, WHITE, "✓")
        self.hint_btn = Button(30, 680, 80, 50, "HINT", ORANGE, (255, 130, 80), WHITE, "💡")
        self.skip_btn = Button(SCREEN_W - 110, 680, 80, 50, "SKIP", BLUE, (80, 150, 220), WHITE, "⏭")
        
        self.start_new_round()
    
    def start_new_round(self):
        if self.round >= ROUNDS_PER_GAME:
            self.next_screen = "result"
            return
        
        available = [w for w in WORDS if w["word"] not in self.words_used]
        if not available:
            self.words_used = []
            available = WORDS
        
        entry = random.choice(available)
        self.current_word = entry["word"]
        self.current_hint = entry["hint"]
        self.words_used.append(self.current_word)
        
        self.round += 1
        self.hint_shown = False
        self.start_time = time.time()
        
        # Scrambled tiles
        scrambled = scramble_word(self.current_word)
        self.tiles = []
        n = len(scrambled)
        spacing = 65
        total_w = n * spacing - 10
        start_x = SCREEN_W//2 - total_w//2
        
        for i, letter in enumerate(scrambled):
            self.tiles.append(LetterTile(letter, start_x + i * spacing, 430))
        
        # Answer slots
        self.slots = []
        total_w = n * spacing - 10
        start_x = SCREEN_W//2 - total_w//2
        for i in range(n):
            self.slots.append(AnswerSlot(start_x + i * spacing, 310))
    
    def show_message(self, text):
        self.message = text
        self.message_timer = 90
    
    def check_answer(self):
        answer = ''.join(slot.letter or '' for slot in self.slots)
        
        if len(answer) < len(self.current_word):
            self.show_message("Fill all slots!")
            return
        
        if answer == self.current_word:
            self.coins += COINS_CORRECT
            for slot in self.slots:
                slot.is_correct = True
            self.show_message(f"✓ CORRECT! +{COINS_CORRECT} coins")
            
            for _ in range(40):
                self.particles.append(Particle(
                    random.randint(80, SCREEN_W-80),
                    random.randint(280, 330)
                ))
            
            pygame.time.set_timer(pygame.USEREVENT + 1, 1500, loops=1)
        else:
            for slot in self.slots:
                slot.is_correct = False
            self.show_message("✗ Wrong! Try again")
            pygame.time.set_timer(pygame.USEREVENT + 2, 1200, loops=1)
    
    def handle_event(self, event):
        if event.type == pygame.USEREVENT + 1:
            self.start_new_round()
            return
        
        if event.type == pygame.USEREVENT + 2:
            for tile in self.tiles:
                tile.is_selected = False
            for slot in self.slots:
                slot.letter = None
                slot.is_correct = None
            return
        
        if self.shuffle_btn.is_clicked(event):
            available = [t for t in self.tiles if not t.is_selected]
            random.shuffle(available)
            idx = 0
            for tile in self.tiles:
                if not tile.is_selected:
                    tile.letter = available[idx].letter
                    idx += 1
        
        if self.hint_btn.is_clicked(event) and not self.hint_shown:
            self.hint_shown = True
            self.coins += COINS_HINT
            self.show_message(f"Hint shown! ({COINS_HINT} coins)")
        
        if self.skip_btn.is_clicked(event):
            self.show_message("Skipped!")
            pygame.time.set_timer(pygame.USEREVENT + 1, 1000, loops=1)
        
        if self.submit_btn.is_clicked(event):
            self.check_answer()
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos
            
            for tile in self.tiles:
                if tile.is_clicked(mouse_pos) and not tile.is_selected:
                    for slot in self.slots:
                        if slot.letter is None:
                            slot.letter = tile.letter
                            tile.is_selected = True
                            break
                    break
            
            for slot in self.slots:
                if slot.is_clicked(mouse_pos) and slot.letter:
                    for tile in self.tiles:
                        if tile.letter == slot.letter and tile.is_selected:
                            tile.is_selected = False
                            slot.letter = None
                            break
                    break
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.check_answer()
            elif event.key == pygame.K_BACKSPACE:
                for slot in reversed(self.slots):
                    if slot.letter:
                        for tile in self.tiles:
                            if tile.letter == slot.letter and tile.is_selected:
                                tile.is_selected = False
                                break
                        slot.letter = None
                        break
    
    def update(self):
        mouse_pos = pygame.mouse.get_pos()
        
        self.shuffle_btn.update(mouse_pos)
        self.submit_btn.update(mouse_pos)
        self.hint_btn.update(mouse_pos)
        self.skip_btn.update(mouse_pos)
        
        for tile in self.tiles:
            if not tile.is_selected:
                tile.update(mouse_pos)
        
        self.particles = [p for p in self.particles if p.update()]
        
        if self.message_timer > 0:
            self.message_timer -= 1
        
        elapsed = time.time() - self.start_time
        if elapsed >= TIME_PER_WORD:
            self.show_message("⏱ Time's up!")
            pygame.time.set_timer(pygame.USEREVENT + 1, 1500, loops=1)
    
    def draw(self):
        if self.bg:
            screen.blit(self.bg, (0, 0))
        else:
            draw_gradient_rect(screen, pygame.Rect(0, 0, SCREEN_W, SCREEN_H),
                             PINK_LIGHT, PINK)
        
        # Main panel
        panel = pygame.Rect(20, 80, SCREEN_W-40, 580)
        draw_shadow_rect(screen, CREAM, panel, 25)
        
        # Top bar
        top_bar = pygame.Rect(30, 20, SCREEN_W-60, 50)
        draw_shadow_rect(screen, WHITE, top_bar, 15)
        
        # Round indicator
        draw_text(screen, f"📝 {self.round}/10", FONT_NORMAL, BLACK, 80, 45)
        
        # Coins
        draw_coin(screen, SCREEN_W//2 - 30, 45, 18)
        draw_text(screen, str(self.coins), FONT_NORMAL, BLACK, SCREEN_W//2 + 20, 45)
        
        # Timer
        elapsed = min(time.time() - self.start_time, TIME_PER_WORD)
        remaining = TIME_PER_WORD - elapsed
        draw_text(screen, f"⏱ {int(remaining)}s", FONT_NORMAL, BLACK, SCREEN_W - 70, 45)
        
        # Progress bar
        bar_rect = pygame.Rect(40, 110, SCREEN_W-80, 20)
        pygame.draw.rect(screen, GRAY_LIGHT, bar_rect, border_radius=10)
        
        progress = (remaining / TIME_PER_WORD) * (SCREEN_W - 80)
        if progress > 0:
            if remaining > 15:
                bar_color = GREEN
            elif remaining > 5:
                bar_color = YELLOW
            else:
                bar_color = CORAL
            filled = pygame.Rect(40, 110, int(progress), 20)
            pygame.draw.rect(screen, bar_color, filled, border_radius=10)
        
        # Hint
        hint_rect = pygame.Rect(40, 155, SCREEN_W-80, 50)
        draw_rounded_rect(screen, WHITE, hint_rect, 12)
        if self.hint_shown:
            draw_text(screen, f"💡 {self.current_hint}", FONT_SMALL, PINK_DARK, SCREEN_W//2, 180)
        else:
            draw_text(screen, "💡 Click HINT for clue", FONT_SMALL, GRAY_LIGHT, SCREEN_W//2, 180)
        
        # Answer label
        draw_text(screen, "YOUR ANSWER:", FONT_SMALL, PINK_DARK, SCREEN_W//2, 260)
        
        # Slots
        for slot in self.slots:
            slot.draw(screen)
        
        # Tiles label
        draw_text(screen, "LETTERS:", FONT_SMALL, PINK_DARK, SCREEN_W//2, 385)
        
        # Tiles
        for tile in self.tiles:
            if not tile.is_selected:
                tile.draw(screen)
        
        # Particles
        for p in self.particles:
            p.draw(screen)
        
        # Message
        if self.message_timer > 0:
            alpha = min(255, self.message_timer * 3)
            msg_rect = pygame.Rect(SCREEN_W//2 - 150, 220, 300, 45)
            s = pygame.Surface((300, 45), pygame.SRCALPHA)
            pygame.draw.rect(s, (*WHITE, alpha), (0, 0, 300, 45), border_radius=12)
            screen.blit(s, msg_rect.topleft)
            
            surf = FONT_NORMAL.render(self.message, True, PINK_DARK)
            surf.set_alpha(alpha)
            rect = surf.get_rect(center=(SCREEN_W//2, 242))
            screen.blit(surf, rect)
        
        # Buttons
        self.shuffle_btn.draw(screen)
        self.submit_btn.draw(screen)
        self.hint_btn.draw(screen)
        self.skip_btn.draw(screen)

# ═══════════════════════════════════════════════════════════════
#  RESULT SCREEN
# ═══════════════════════════════════════════════════════════════
class ResultScreen:
    def __init__(self, coins, rounds):
        self.bg = load_bg('bg_menu')
        self.coins = coins
        self.rounds = rounds
        self.particles = []
        
        for _ in range(80):
            self.particles.append(Particle(
                random.randint(50, SCREEN_W-50),
                random.randint(-50, 200)
            ))
        
        self.play_btn = Button(SCREEN_W//2 - 110, 480, 220, 60, "PLAY AGAIN", GREEN, GREEN_DARK, WHITE, "🔄")
        self.menu_btn = Button(SCREEN_W//2 - 110, 560, 220, 60, "MAIN MENU", PINK, PINK_DARK, WHITE, "🏠")
        self.next_screen = None
    
    def handle_event(self, event):
        if self.play_btn.is_clicked(event):
            self.next_screen = "game"
        elif self.menu_btn.is_clicked(event):
            self.next_screen = "splash"
    
    def update(self):
        mouse_pos = pygame.mouse.get_pos()
        self.play_btn.update(mouse_pos)
        self.menu_btn.update(mouse_pos)
        self.particles = [p for p in self.particles if p.update()]
        
        if random.random() < 0.15:
            self.particles.append(Particle(
                random.randint(100, SCREEN_W-100),
                random.randint(200, 300)
            ))
    
    def draw(self):
        draw_gradient_rect(screen, pygame.Rect(0, 0, SCREEN_W, SCREEN_H),
                         CREAM, PINK_LIGHT)
        
        for p in self.particles:
            p.draw(screen)
        
        # Result panel
        panel = pygame.Rect(40, 120, SCREEN_W-80, 330)
        draw_shadow_rect(screen, WHITE, panel, 25)
        
        draw_text(screen, "🏆 GAME OVER! 🏆", FONT_TITLE, PINK_DARK, SCREEN_W//2, 170)
        
        draw_text(screen, "TOTAL COINS", FONT_NORMAL, PINK, SCREEN_W//2, 240)
        draw_text(screen, str(self.coins), FONT_HUGE, YELLOW_DARK, SCREEN_W//2, 300)
        
        draw_text(screen, f"Completed: {self.rounds}/{ROUNDS_PER_GAME} rounds", 
                 FONT_SMALL, BLACK, SCREEN_W//2, 360)
        
        if self.coins >= 400:
            grade = "EXCELLENT! 🌟"
        elif self.coins >= 250:
            grade = "GREAT JOB! 👍"
        elif self.coins >= 150:
            grade = "GOOD! 💪"
        else:
            grade = "KEEP TRYING! 📚"
        
        draw_text(screen, grade, FONT_MEDIUM, GREEN, SCREEN_W//2, 400)
        
        self.play_btn.draw(screen)
        self.menu_btn.draw(screen)

# ═══════════════════════════════════════════════════════════════
#  MAIN LOOP
# ═══════════════════════════════════════════════════════════════
def main():
    current_screen = SplashScreen()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if not isinstance(current_screen, SplashScreen):
                    current_screen = SplashScreen()
            
            current_screen.handle_event(event)
        
        current_screen.update()
        current_screen.draw()
        pygame.display.flip()
        clock.tick(FPS)
        
        next_scr = getattr(current_screen, 'next_screen', None)
        if next_scr == "splash":
            current_screen = SplashScreen()
        elif next_scr == "howto":
            current_screen = HowToScreen()
        elif next_scr == "game" or next_scr == "game2":
            current_screen = GameScreen()
        elif next_scr == "result":
            if isinstance(current_screen, GameScreen):
                current_screen = ResultScreen(current_screen.coins, current_screen.round)

if __name__ == "__main__":
    main()