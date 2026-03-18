import pygame
from colors import *
from config import *
from utils import *

# Colors untuk screen ni
PINK_MAIN = (255, 160, 180)
PINK_DARK = (220, 110, 140)
GREEN = (100, 200, 130)
GREEN_DARK = (70, 160, 100)
BLUE = (100, 160, 220)

class NameEntryScreen:
    def __init__(self, fonts):
        self.fonts = fonts
        self.next_screen = None
        self.next_screen_data = None
        
        # Player names
        self.names = ["", ""]
        self.active_field = 0  # 0 = player 1, 1 = player 2
        
        # Input field rects
        field_w = 280
        field_h = 55
        cx = SCREEN_WIDTH // 2
        
        self.fields = [
            pygame.Rect(cx - field_w//2, 280, field_w, field_h),  # Player 1
            pygame.Rect(cx - field_w//2, 390, field_w, field_h),  # Player 2
        ]
        
        # Back button
        self.back_btn = pygame.Rect(20, 20, 80, 40)
        
        # Start button
        btn_w = 260
        self.start_btn = pygame.Rect(cx - btn_w//2, 510, btn_w, 65)
        
        self.hovered_btn = None
        self.cursor_timer = 0
        self.show_cursor = True
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos
            
            # Back button
            if self.back_btn.collidepoint(mouse_pos):
                self.next_screen = "menu"
                return
            
            # Start button
            if self.start_btn.collidepoint(mouse_pos):
                self._try_start()
                return
            
            # Click on input fields
            for i, field in enumerate(self.fields):
                if field.collidepoint(mouse_pos):
                    self.active_field = i
                    return
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                self.active_field = (self.active_field + 1) % 2
            
            elif event.key == pygame.K_RETURN:
                if self.active_field == 0:
                    self.active_field = 1
                else:
                    self._try_start()
            
            elif event.key == pygame.K_BACKSPACE:
                if self.names[self.active_field]:
                    self.names[self.active_field] = self.names[self.active_field][:-1]
            
            else:
                char = event.unicode
                if char.isalpha() or char == ' ':
                    if len(self.names[self.active_field]) < 12:
                        self.names[self.active_field] += char.upper()
    
    def _try_start(self):
        name1 = self.names[0].strip() or "PLAYER 1"
        name2 = self.names[1].strip() or "PLAYER 2"
        self.next_screen = "game_2player_start"
        self.next_screen_data = {"name1": name1, "name2": name2}
    
    def update(self):
        mouse_pos = pygame.mouse.get_pos()
        
        if self.back_btn.collidepoint(mouse_pos):
            self.hovered_btn = "back"
        elif self.start_btn.collidepoint(mouse_pos):
            self.hovered_btn = "start"
        else:
            self.hovered_btn = None
        
        # Cursor blink
        self.cursor_timer += 1
        if self.cursor_timer >= 30:
            self.cursor_timer = 0
            self.show_cursor = not self.show_cursor
    
    def draw(self, screen):
        # Background gradient
        draw_gradient_rect(screen,
                          pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
                          (255, 230, 235), (255, 210, 220))
        
        # Decorative circles
        self._draw_decorations(screen)
        
        # Back button
        back_color = PINK_DARK if self.hovered_btn == "back" else PINK_MAIN
        draw_shadow_rect(screen, back_color, self.back_btn, 10)
        draw_text(screen, "< BACK", self.fonts['small'], WHITE,
                 self.back_btn.centerx, self.back_btn.centery)
        
        # Title
        draw_text_with_shadow(screen, "2 PLAYER", self.fonts['title'],
                             PINK_MAIN, PINK_DARK,
                             SCREEN_WIDTH//2, 130, 3)
        draw_text_with_shadow(screen, "GAMES", self.fonts['title'],
                             PINK_MAIN, PINK_DARK,
                             SCREEN_WIDTH//2, 175, 3)
        
        # Player 1 label + field
        draw_text(screen, "insert name player 1", self.fonts['small'], GRAY_DARK,
                 SCREEN_WIDTH//2, 260)
        self._draw_input_field(screen, 0)
        
        # Player 2 label + field
        draw_text(screen, "insert name player 2", self.fonts['small'], GRAY_DARK,
                 SCREEN_WIDTH//2, 370)
        self._draw_input_field(screen, 1)
        
        # Start button
        start_color = GREEN_DARK if self.hovered_btn == "start" else GREEN
        draw_shadow_rect(screen, start_color, self.start_btn, 30)
        draw_text(screen, "▶  START GAME", self.fonts['medium'], WHITE,
                 self.start_btn.centerx, self.start_btn.centery)
        
        # Tip
        draw_text(screen, "Press TAB to switch field • ENTER to start",
                 self.fonts['tiny'], GRAY, SCREEN_WIDTH//2, SCREEN_HEIGHT - 30)
    
    def _draw_input_field(self, screen, idx):
        field = self.fields[idx]
        is_active = self.active_field == idx
        
        # Shadow + bg
        draw_shadow_rect(screen, WHITE, field, 28)
        
        # Border
        border_color = PINK_MAIN if is_active else GRAY
        border_w = 3 if is_active else 2
        pygame.draw.rect(screen, border_color, field, border_w, border_radius=28)
        
        # Text + cursor
        display = self.names[idx]
        if is_active and self.show_cursor:
            display += "|"
        
        color = BLACK if self.names[idx] else GRAY
        draw_text(screen, display or ("player " + str(idx+1)),
                 self.fonts['normal'], color,
                 field.centerx, field.centery)
    
    def _draw_decorations(self, screen):
        # Decorative alphabet blocks like splash screen
        positions = [(40, 60), (330, 80), (50, 700), (340, 720), (20, 400), (360, 350)]
        colors_list = [PINK_MAIN, BLUE, GREEN, PINK_DARK, YELLOW_BTN, PINK_MAIN]
        letters = ['A', 'B', 'W', 'S', 'E', 'R']
        
        for i, (x, y) in enumerate(positions):
            size = 45
            rect = pygame.Rect(x - size//2, y - size//2, size, size)
            surf = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.rect(surf, (*colors_list[i], 180), (0, 0, size, size), border_radius=10)
            pygame.draw.rect(surf, (0,0,0,40), (0, 0, size, size), 2, border_radius=10)
            screen.blit(surf, rect.topleft)
            draw_text(screen, letters[i], self.fonts['small'], WHITE, x, y)