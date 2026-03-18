import pygame
from colors import *
from config import *
from utils import *
from music_manager import get_music_manager

PINK_MAIN  = (255, 160, 180)
PINK_DARK  = (220, 100, 130)

class SplashScreen:
    def __init__(self, fonts):
        self.fonts      = fonts
        self.bg_image   = load_background('bg_menu', SCREEN_WIDTH, SCREEN_HEIGHT)
        self.next_screen = None
        self.sfx        = get_music_manager()

        self.btn_1player = pygame.Rect(BTN_1PLAYER_X, BTN_1PLAYER_Y, BTN_WIDTH, BTN_HEIGHT)
        self.btn_2player = pygame.Rect(BTN_2PLAYER_X, BTN_2PLAYER_Y, BTN_WIDTH, BTN_HEIGHT)
        self.btn_howto   = pygame.Rect(BTN_HOWTO_X,   BTN_HOWTO_Y,   BTN_WIDTH, BTN_HEIGHT)
        self.btn_exit    = pygame.Rect(BTN_EXIT_X,    BTN_EXIT_Y,    BTN_WIDTH, BTN_HEIGHT)

        self.hovered_btn = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_1player.collidepoint(event.pos):
                self.sfx.play('menu_btn')
                self.next_screen = "game_1player"
            elif self.btn_2player.collidepoint(event.pos):
                self.sfx.play('menu_btn')
                self.next_screen = "game_2player"
            elif self.btn_howto.collidepoint(event.pos):
                self.sfx.play('menu_btn')
                self.next_screen = "howto"
            elif self.btn_exit.collidepoint(event.pos):
                self.sfx.play('menu_btn')
                pygame.time.wait(120)   # bagi bunyi sempat keluar sebelum quit
                pygame.quit()
                import sys; sys.exit()

    def update(self):
        mouse_pos = pygame.mouse.get_pos()
        if   self.btn_1player.collidepoint(mouse_pos): self.hovered_btn = "1player"
        elif self.btn_2player.collidepoint(mouse_pos): self.hovered_btn = "2player"
        elif self.btn_howto.collidepoint(mouse_pos):   self.hovered_btn = "howto"
        elif self.btn_exit.collidepoint(mouse_pos):    self.hovered_btn = "exit"
        else:                                          self.hovered_btn = None

    def draw(self, screen):
        # Background
        if self.bg_image:
            screen.blit(self.bg_image, (0, 0))
        else:
            draw_gradient_rect(screen,
                               pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
                               BG_LIGHT, BG_DARK)

        # Decorative squares
        square_colors = [SQUARE_LIGHT, SQUARE_PINK, SQUARE_CREAM,
                         SQUARE_LIGHT, SQUARE_PINK, SQUARE_CREAM]
        for i, (x, y) in enumerate(SQUARE_POSITIONS):
            draw_decorative_square(screen, square_colors[i % len(square_colors)], x, y, SQUARE_SIZE)

        # Title
        title_x = SCREEN_WIDTH // 2
        draw_text(screen, "WORD",     self.fonts['huge'], TITLE_SHADOW, title_x+4, TITLE_Y-25+4)
        draw_text(screen, "SCRAMBLE", self.fonts['huge'], TITLE_SHADOW, title_x+4, TITLE_Y+25+4)
        draw_text(screen, "WORD",     self.fonts['huge'], TITLE_PINK,   title_x,   TITLE_Y-25)
        draw_text(screen, "SCRAMBLE", self.fonts['huge'], TITLE_PINK,   title_x,   TITLE_Y+25)

        # Buttons
        self._draw_player_button(screen, self.btn_1player, "1", "PLAYER",  BADGE_RED)
        self._draw_player_button(screen, self.btn_2player, "2", "PLAYERS", BADGE_BLUE)
        self._draw_simple_button(screen, self.btn_howto,   "HOW TO PLAY", YELLOW_BTN, YELLOW_BTN_TEXT)
        self._draw_simple_button(screen, self.btn_exit,    "EXIT",        ORANGE_BTN, ORANGE_BTN_TEXT)

    def _draw_player_button(self, screen, rect, number, text, badge_color):
        shadow_rect = pygame.Rect(rect.x+4, rect.y+4, rect.width, rect.height)
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0,0,0,60),
                         (0,0,shadow_rect.width,shadow_rect.height), border_radius=BTN_RADIUS)
        screen.blit(shadow_surf, shadow_rect.topleft)

        draw_rounded_rect(screen, PLAYER_BTN_BG, rect, BTN_RADIUS)

        inner_w = rect.width - 40
        inner_h = rect.height - 30
        inner   = pygame.Rect(rect.centerx - inner_w//2, rect.centery - inner_h//2 + 5, inner_w, inner_h)
        draw_rounded_rect(screen, PLAYER_BTN_CORAL, inner, 30)

        draw_text(screen, text, self.fonts['medium'], PLAYER_BTN_TEXT, rect.centerx, rect.centery+5)

        draw_circle_badge(screen, number, self.fonts['title'], badge_color, WHITE,
                          rect.centerx, rect.top + BADGE_OFFSET_Y, BADGE_SIZE//2)

    def _draw_simple_button(self, screen, rect, text, bg_color, text_color):
        shadow_rect = pygame.Rect(rect.x+4, rect.y+4, rect.width, rect.height)
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0,0,0,60),
                         (0,0,shadow_rect.width,shadow_rect.height), border_radius=BTN_RADIUS)
        screen.blit(shadow_surf, shadow_rect.topleft)
        draw_rounded_rect(screen, bg_color, rect, BTN_RADIUS)
        pygame.draw.rect(screen, (255,255,255,100), rect, 3, border_radius=BTN_RADIUS)
        draw_text(screen, text, self.fonts['medium'], text_color, rect.centerx, rect.centery)