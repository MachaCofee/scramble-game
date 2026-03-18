import pygame
from colors import *
from config import *
from utils import *

PINK_MAIN  = (255, 160, 180)
PINK_DARK  = (220, 100, 130)
ORANGE     = (255, 160, 80)
PURPLE_BG  = (220, 215, 245)


class HowToScreen:
    def __init__(self, fonts):
        self.fonts       = fonts
        self.next_screen = None

        self.back_btn = pygame.Rect(15, 15, 44, 44)
        self.hovered_btn = None

        # Scroll
        self.scroll_y      = 0
        self.max_scroll    = 0
        self.scroll_speed  = 20

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_btn.collidepoint(event.pos):
                    self.next_screen = "menu"
            # Scroll with mouse wheel
            if event.button == 4:
                self.scroll_y = max(0, self.scroll_y - self.scroll_speed)
            if event.button == 5:
                self.scroll_y = min(self.max_scroll, self.scroll_y + self.scroll_speed)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.next_screen = "menu"
            if event.key == pygame.K_DOWN:
                self.scroll_y = min(self.max_scroll, self.scroll_y + self.scroll_speed)
            if event.key == pygame.K_UP:
                self.scroll_y = max(0, self.scroll_y - self.scroll_speed)

    def update(self):
        mp = pygame.mouse.get_pos()
        self.hovered_btn = "back" if self.back_btn.collidepoint(mp) else None

    def draw(self, screen):
        # ── Background ──
        screen.fill(PURPLE_BG)

        # ── Top bar ──
        top_bar = pygame.Rect(0, 0, SCREEN_WIDTH, 65)
        pygame.draw.rect(screen, WHITE, top_bar)
        pygame.draw.line(screen, GRAY_LIGHT, (0, 65), (SCREEN_WIDTH, 65), 2)

        # Back button ( < arrow in circle )
        bc = (200, 195, 230) if self.hovered_btn == "back" else WHITE
        pygame.draw.circle(screen, bc, (self.back_btn.centerx, self.back_btn.centery), 20)
        pygame.draw.circle(screen, GRAY_LIGHT, (self.back_btn.centerx, self.back_btn.centery), 20, 2)
        draw_text(screen, "<", self.fonts['medium'], GRAY_DARK,
                  self.back_btn.centerx, self.back_btn.centery)

        # Title "GAME INFO"
        draw_text(screen, "GAME INFO", self.fonts['title'], BLACK,
                  SCREEN_WIDTH // 2 + 15, 32)

        # ── Scrollable content surface ──
        content_h = 1100
        content   = pygame.Surface((SCREEN_WIDTH, content_h))
        content.fill(PURPLE_BG)

        cy = 20  # current y on content surface

        # ── WORD SCRAMBLE title ──
        title_surf = self.fonts['title'].render("WORD SCRAMBLE", True, ORANGE)
        content.blit(title_surf, title_surf.get_rect(center=(SCREEN_WIDTH // 2, cy + 24)))
        cy += 60

        # ── Description box ──
        desc_lines = [
            "Unscramble the mixed letters to form",
            "correct words.",
            "Sharpen your vocabulary and thinking",
            "speed as the levels get more",
            "challenging.",
        ]
        line_h   = 30
        padding  = 20
        box_h    = len(desc_lines) * line_h + padding * 2
        desc_box = pygame.Rect(20, cy, SCREEN_WIDTH - 40, box_h)
        pygame.draw.rect(content, WHITE, desc_box, border_radius=12)
        pygame.draw.rect(content, GRAY_LIGHT, desc_box, 2, border_radius=12)
        for i, line in enumerate(desc_lines):
            txt = self.fonts['small'].render(line, True, BLACK)
            content.blit(txt, txt.get_rect(center=(SCREEN_WIDTH // 2, cy + padding + i * line_h + line_h // 2)))
        cy += box_h + 25

        # ── HOW TO PLAY section ──
        cy = self._draw_section_title(content, "HOW TO PLAY", PINK_MAIN, cy)

        steps = [
            ("1", "Look at the scrambled letters", PINK_MAIN),
            ("2", "Tap letters to fill in the answer slots", (100, 200, 130)),
            ("3", "Press SUBMIT to check your answer", (100, 160, 220)),
            ("4", "Use HINT if you need a clue (-10 coins)", ORANGE),
            ("5", "Use SKIP to skip a hard word", (180, 140, 220)),
            ("6", "Use SHUFFLE to rearrange letters", (100, 200, 130)),
        ]

        for num, text, color in steps:
            cy = self._draw_step(content, num, text, color, cy)
            cy += 8

        cy += 10

        # ── SCORING section ──
        cy = self._draw_section_title(content, "SCORING", (180, 140, 220), cy)

        scores = [
            ("Correct answer", "+50 coins", (100, 200, 130)),
            ("Use hint",       "-10 coins", (255, 120, 120)),
        ]
        for label, value, color in scores:
            cy = self._draw_score_row(content, label, value, color, cy)
            cy += 6

        cy += 10

        # ── 2 PLAYER MODE section ──
        cy = self._draw_section_title(content, "2 PLAYER MODE", (100, 160, 220), cy)

        twop_lines = [
            "Players take turns answering words.",
            "Each correct answer earns coins for",
            "that player. The player with the most",
            "coins at the end WINS!",
        ]
        line_h   = 30
        padding  = 20
        box_h    = len(twop_lines) * line_h + padding * 2
        twop_box = pygame.Rect(20, cy, SCREEN_WIDTH - 40, box_h)
        pygame.draw.rect(content, WHITE, twop_box, border_radius=12)
        pygame.draw.rect(content, GRAY_LIGHT, twop_box, 2, border_radius=12)
        for i, line in enumerate(twop_lines):
            txt = self.fonts['small'].render(line, True, BLACK)
            content.blit(txt, txt.get_rect(center=(SCREEN_WIDTH // 2, cy + padding + i * line_h + line_h // 2)))
        cy += box_h + 25

        # ── CONTROLS section ──
        cy = self._draw_section_title(content, "CONTROLS", ORANGE, cy)

        controls = [
            ("ENTER",     "Submit answer"),
            ("BACKSPACE", "Remove last letter"),
            ("ESC",       "Back to menu"),
        ]
        for key, desc in controls:
            cy = self._draw_control_row(content, key, desc, cy)
            cy += 6

        cy += 30

        # Good luck message
        gl = self.fonts['medium'].render("Good luck!", True, PINK_DARK)
        content.blit(gl, gl.get_rect(center=(SCREEN_WIDTH // 2, cy)))
        cy += 50

        # Update max scroll
        self.max_scroll = max(0, cy - (SCREEN_HEIGHT - 65))

        # Blit scrolled content
        screen.blit(content, (0, 65), pygame.Rect(0, self.scroll_y, SCREEN_WIDTH, SCREEN_HEIGHT - 65))

        # Scrollbar (if needed)
        if self.max_scroll > 0:
            bar_h     = max(40, int((SCREEN_HEIGHT - 65) / (cy) * (SCREEN_HEIGHT - 65)))
            bar_y     = 65 + int(self.scroll_y / self.max_scroll * (SCREEN_HEIGHT - 65 - bar_h))
            bar_rect  = pygame.Rect(SCREEN_WIDTH - 6, bar_y, 4, bar_h)
            pygame.draw.rect(screen, GRAY, bar_rect, border_radius=2)

    # ── Helper draw methods ─────────────────────────────────────
    def _draw_section_title(self, surf, text, color, y):
        # Coloured left bar + bold text
        bar = pygame.Rect(20, y, 5, 32)
        pygame.draw.rect(surf, color, bar, border_radius=3)
        txt = self.fonts['medium'].render(text, True, color)
        surf.blit(txt, (32, y + 4))
        return y + 46

    def _draw_step(self, surf, num, text, color, y):
        row_h = 46
        box   = pygame.Rect(20, y, SCREEN_WIDTH - 40, row_h)
        pygame.draw.rect(surf, WHITE, box, border_radius=10)

        # Number circle
        pygame.draw.circle(surf, color, (50, y + row_h // 2), 16)
        n_txt = self.fonts['small'].render(num, True, WHITE)
        surf.blit(n_txt, n_txt.get_rect(center=(50, y + row_h // 2)))

        # Step text
        t_txt = self.fonts['small'].render(text, True, BLACK)
        surf.blit(t_txt, (74, y + row_h // 2 - t_txt.get_height() // 2))

        return y + row_h

    def _draw_score_row(self, surf, label, value, color, y):
        row_h = 44
        box   = pygame.Rect(20, y, SCREEN_WIDTH - 40, row_h)
        pygame.draw.rect(surf, WHITE, box, border_radius=10)

        l_txt = self.fonts['small'].render(label, True, BLACK)
        v_txt = self.fonts['medium'].render(value, True, color)
        surf.blit(l_txt, (35, y + row_h // 2 - l_txt.get_height() // 2))
        surf.blit(v_txt, v_txt.get_rect(right=SCREEN_WIDTH - 35,
                                         centery=y + row_h // 2))
        return y + row_h

    def _draw_control_row(self, surf, key, desc, y):
        row_h = 42
        box   = pygame.Rect(20, y, SCREEN_WIDTH - 40, row_h)
        pygame.draw.rect(surf, WHITE, box, border_radius=10)

        # Key badge
        key_box = pygame.Rect(30, y + 8, 90, 26)
        pygame.draw.rect(surf, GRAY_LIGHT, key_box, border_radius=6)
        pygame.draw.rect(surf, GRAY, key_box, 1, border_radius=6)
        k_txt = self.fonts['tiny'].render(key, True, GRAY_DARK)
        surf.blit(k_txt, k_txt.get_rect(center=key_box.center))

        d_txt = self.fonts['small'].render(desc, True, BLACK)
        surf.blit(d_txt, (130, y + row_h // 2 - d_txt.get_height() // 2))

        return y + row_h