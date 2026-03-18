import pygame
import time
import random
from colors import *
from config import *
from utils import *
from words import get_random_word, scramble_word
from music_manager import get_music_manager

PINK_MAIN  = (255, 160, 180)
PINK_DARK  = (220, 100, 130)
GREEN      = (100, 200, 130)
GREEN_DARK = (70,  160, 100)
BLUE_BTN   = (100, 160, 220)
BLUE_DARK  = (70,  120, 190)

ROUNDS_2P = 5   # 2-player guna 5 soalan sahaja

Y_BACKROW   = 0
Y_TOPBAR    = 40
Y_STATS     = 102
Y_TIMERBAR  = 142
Y_HINT_BOX  = 158
Y_ANS_LABEL = 216
Y_SLOTS     = 242
Y_LET_LABEL = 312
Y_TILES     = 338
Y_SHUFFLE   = 408
Y_SUBMIT    = 472
Y_SMALLBTN  = 540
Y_TURN      = 618

TILE_SZ = 52
SLOT_SZ = 52
BIG_BW  = 210
BIG_BH  = 50
SM_BW   = 85
SM_BH   = 58


class GameScreen2P:
    def __init__(self, fonts, player1_name="PLAYER 1", player2_name="PLAYER 2"):
        self.fonts          = fonts
        self.next_screen    = None
        self.next_screen_data = {}
        self.player_names   = [player1_name[:10], player2_name[:10]]
        self.scores         = [0, 0]
        self.rounds_won     = [0, 0]
        self.current_player = 0
        self.current_round  = 0
        self.used_words     = []
        self.hint_shown     = False
        self.message        = ""
        self.message_timer  = 0
        self.game_over      = False
        self.tiles          = []
        self.slots          = []
        self._advance_timer = 0
        self._reset_timer   = 0
        self._last_tick_sec = -1
        self.sfx            = get_music_manager()

        cx = SCREEN_WIDTH // 2
        self.back_btn      = pygame.Rect(8, 5, 72, 28)
        self.shuffle_btn   = pygame.Rect(cx - BIG_BW//2, Y_SHUFFLE, BIG_BW, BIG_BH)
        self.submit_btn    = pygame.Rect(cx - BIG_BW//2, Y_SUBMIT,  BIG_BW, BIG_BH)
        self.hint_btn      = pygame.Rect(25, Y_SMALLBTN, SM_BW, SM_BH)
        self.skip_btn      = pygame.Rect(SCREEN_WIDTH - 25 - SM_BW, Y_SMALLBTN, SM_BW, SM_BH)

        self.hovered_btn = None
        self.start_new_round()

    def start_new_round(self):
        if self.current_round >= ROUNDS_2P:
            self.game_over = True
            self.sfx.play('winner')
            self.next_screen = "winner_2p"
            self.next_screen_data = {
                'names':        self.player_names,
                'scores':       self.scores,
                'rounds_won':   self.rounds_won,
                'total_rounds': ROUNDS_2P,
            }
            return

        entry = get_random_word(self.used_words)
        self.current_word  = entry["word"]
        self.current_hint  = entry["hint"]
        self.used_words.append(self.current_word)
        self.current_round  += 1
        self.hint_shown      = False
        self.start_time      = time.time()
        self.current_player  = (self.current_round - 1) % 2
        self._advance_timer  = 0
        self._reset_timer    = 0
        self._last_tick_sec  = -1

        scrambled = scramble_word(self.current_word)
        n        = len(scrambled)
        spacing  = min(62, (SCREEN_WIDTH - 40) // n)
        total_w  = (n - 1) * spacing + TILE_SZ
        sx       = (SCREEN_WIDTH - total_w) // 2 + TILE_SZ // 2

        self.tiles = [LetterTile2P(c, sx + i*spacing, Y_TILES + TILE_SZ//2, self.fonts, TILE_SZ, i)
                      for i, c in enumerate(scrambled)]
        self.slots = [AnswerSlot2P(sx + i*spacing, Y_SLOTS + SLOT_SZ//2, self.fonts, SLOT_SZ)
                      for i in range(n)]

    def show_message(self, text):
        self.message       = text
        self.message_timer = 90

    def _reset_slots(self):
        for t in self.tiles:
            t.is_selected = False
            t.slot_index  = None
        for s in self.slots:
            s.letter     = None
            s.tile_index = None
            s.is_correct = None

    def check_answer(self):
        answer = ''.join(s.letter or '' for s in self.slots)
        if len(answer) < len(self.current_word):
            self.sfx.play('btn_click')
            self.show_message("Fill all slots first!"); return
        if answer == self.current_word:
            self.sfx.play('correct')
            self.scores[self.current_player]     += COINS_CORRECT
            self.rounds_won[self.current_player] += 1
            for s in self.slots: s.is_correct = True
            self.show_message(f"CORRECT! {self.player_names[self.current_player]} +{COINS_CORRECT}!")
            self._advance_timer = 90
        else:
            self.sfx.play('wrong')
            for s in self.slots: s.is_correct = False
            self.show_message("Wrong! Try again")
            self._reset_timer = 72

    def handle_event(self, event):
        if self.game_over: return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self._advance_timer > 0 or self._reset_timer > 0: return
            if self.back_btn.collidepoint(pos):
                self.sfx.play('btn_click')
                self.next_screen = "menu"; return
            if self.shuffle_btn.collidepoint(pos):
                self.sfx.play('shuffle')
                self._do_shuffle(); return
            if self.hint_btn.collidepoint(pos) and not self.hint_shown:
                self.sfx.play('hint')
                self.hint_shown = True
                self.scores[self.current_player] += COINS_HINT
                self.show_message(f"Hint! ({COINS_HINT} coins)"); return
            if self.skip_btn.collidepoint(pos):
                self.sfx.play('skip')
                self.show_message("Skipped!")
                self._advance_timer = 60; return
            if self.submit_btn.collidepoint(pos):
                self.sfx.play('submit')
                self.check_answer(); return

            for tile in self.tiles:
                if tile.is_clicked(pos) and not tile.is_selected:
                    for slot in self.slots:
                        if slot.letter is None:
                            self.sfx.play('tile_click')
                            slot.letter      = tile.letter
                            slot.tile_index  = tile.index
                            tile.is_selected = True
                            break
                    break

            for slot in self.slots:
                if slot.is_clicked(pos) and slot.letter is not None:
                    self.sfx.play('tile_return')
                    tile_idx        = slot.tile_index
                    slot.letter     = None
                    slot.tile_index = None
                    slot.is_correct = None
                    for tile in self.tiles:
                        if tile.index == tile_idx:
                            tile.is_selected = False
                            break
                    break

        if event.type == pygame.KEYDOWN:
            if self._advance_timer > 0 or self._reset_timer > 0: return
            if event.key == pygame.K_RETURN:
                self.sfx.play('submit')
                self.check_answer()
            elif event.key == pygame.K_BACKSPACE:
                for slot in reversed(self.slots):
                    if slot.letter is not None:
                        self.sfx.play('tile_return')
                        tile_idx        = slot.tile_index
                        slot.letter     = None
                        slot.tile_index = None
                        slot.is_correct = None
                        for tile in self.tiles:
                            if tile.index == tile_idx:
                                tile.is_selected = False
                                break
                        break

    def _do_shuffle(self):
        avail_tiles   = [t for t in self.tiles if not t.is_selected]
        avail_letters = [t.letter for t in avail_tiles]
        random.shuffle(avail_letters)
        for i, t in enumerate(avail_tiles):
            t.letter = avail_letters[i]

    def update(self):
        if self.game_over: return
        mp = pygame.mouse.get_pos()

        if self._advance_timer > 0:
            self._advance_timer -= 1
            if self._advance_timer == 0:
                self.start_new_round()
            return
        if self._reset_timer > 0:
            self._reset_timer -= 1
            if self._reset_timer == 0:
                self._reset_slots()
            return

        if   self.back_btn.collidepoint(mp):    self.hovered_btn = "back"
        elif self.shuffle_btn.collidepoint(mp): self.hovered_btn = "shuffle"
        elif self.submit_btn.collidepoint(mp):  self.hovered_btn = "submit"
        elif self.hint_btn.collidepoint(mp):    self.hovered_btn = "hint"
        elif self.skip_btn.collidepoint(mp):    self.hovered_btn = "skip"
        else:                                   self.hovered_btn = None

        for t in self.tiles:
            if not t.is_selected: t.update(mp)
        if self.message_timer > 0: self.message_timer -= 1

        elapsed   = time.time() - self.start_time
        remaining = int(TIME_PER_WORD - elapsed)

        # Tick sound bila remaining <= 5 saat
        if 0 < remaining <= 5 and remaining != self._last_tick_sec:
            self._last_tick_sec = remaining
            self.sfx.play('tick')

        if elapsed >= TIME_PER_WORD and self._advance_timer == 0:
            self.sfx.play('timesup')
            self.show_message("Time's up!")
            self._advance_timer = 90

    def draw(self, screen):
        if self.game_over: return
        draw_gradient_rect(screen,
                           pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
                           (255, 220, 230), (245, 205, 220))

        self._draw_top_bar(screen)
        self._draw_stats_row(screen)
        self._draw_timer_bar(screen)
        self._draw_hint_box(screen)

        draw_text(screen, "YOUR ANSWER:", self.fonts['small'], PINK_DARK,
                  SCREEN_WIDTH//2, Y_ANS_LABEL)
        for s in self.slots: s.draw(screen)

        draw_text(screen, "LETTERS:", self.fonts['small'], PINK_DARK,
                  SCREEN_WIDTH//2, Y_LET_LABEL)
        for t in self.tiles:
            if not t.is_selected: t.draw(screen)

        draw_shadow_rect(screen,
                         GREEN_DARK if self.hovered_btn == "shuffle" else GREEN,
                         self.shuffle_btn, 25)
        draw_text(screen, "SHUFFLE", self.fonts['medium'], WHITE,
                  self.shuffle_btn.centerx, self.shuffle_btn.centery)

        draw_shadow_rect(screen,
                         GREEN_DARK if self.hovered_btn == "submit" else GREEN,
                         self.submit_btn, 25)
        draw_text(screen, "SUBMIT", self.fonts['medium'], WHITE,
                  self.submit_btn.centerx, self.submit_btn.centery)

        draw_shadow_rect(screen,
                         (220, 110, 60) if self.hovered_btn == "hint" else ORANGE_BTN,
                         self.hint_btn, 18)
        draw_text(screen, "HINT", self.fonts['small'], WHITE,
                  self.hint_btn.centerx, self.hint_btn.centery)

        draw_shadow_rect(screen,
                         BLUE_DARK if self.hovered_btn == "skip" else BLUE_BTN,
                         self.skip_btn, 18)
        draw_text(screen, "SKIP", self.fonts['small'], WHITE,
                  self.skip_btn.centerx, self.skip_btn.centery)

        cp_col  = PINK_DARK if self.current_player == 0 else BLUE_BTN
        turn_bg = pygame.Rect(SCREEN_WIDTH//2 - 120, Y_TURN - 14, 240, 28)
        draw_rounded_rect(screen, WHITE, turn_bg, 14)
        pygame.draw.rect(screen, cp_col, turn_bg, 2, border_radius=14)
        draw_text(screen, f"{self.player_names[self.current_player]}'s turn",
                  self.fonts['small'], cp_col, SCREEN_WIDTH//2, Y_TURN)

        if self.message_timer > 0:
            alpha = min(255, self.message_timer * 4)
            surf  = pygame.Surface((300, 32), pygame.SRCALPHA)
            pygame.draw.rect(surf, (255, 255, 255, alpha), (0, 0, 300, 32), border_radius=16)
            screen.blit(surf, (SCREEN_WIDTH//2 - 150, Y_ANS_LABEL - 16))
            ts = self.fonts['normal'].render(self.message, True, PINK_DARK)
            ts.set_alpha(alpha)
            screen.blit(ts, ts.get_rect(center=(SCREEN_WIDTH//2, Y_ANS_LABEL)))

    def _draw_top_bar(self, screen):
        back_strip = pygame.Surface((SCREEN_WIDTH, 38), pygame.SRCALPHA)
        back_strip.fill((255, 255, 255, 80))
        screen.blit(back_strip, (0, Y_BACKROW))

        bc = PINK_DARK if self.hovered_btn == "back" else PINK_MAIN
        draw_shadow_rect(screen, bc, self.back_btn, 8, shadow_offset=2)
        draw_text(screen, "< BACK", self.fonts['tiny'], WHITE,
                  self.back_btn.centerx, self.back_btn.centery)

        badge_strip = pygame.Surface((SCREEN_WIDTH, 58), pygame.SRCALPHA)
        badge_strip.fill((255, 255, 255, 110))
        screen.blit(badge_strip, (0, Y_TOPBAR))

        bw, bh = 120, 38
        cx = SCREEN_WIDTH // 2
        badge_y = Y_TOPBAR + 10

        p1_active = self.current_player == 0
        p1_col    = PINK_MAIN if p1_active else (230, 205, 215)
        p1        = pygame.Rect(10, badge_y, bw, bh)
        draw_shadow_rect(screen, p1_col, p1, bh//2, shadow_offset=2)
        if p1_active:
            pygame.draw.rect(screen, PINK_DARK, p1, 2, border_radius=bh//2)
        draw_text(screen, self.player_names[0], self.fonts['small'], WHITE,
                  p1.centerx, p1.centery)

        draw_text(screen, "VS", self.fonts['medium'], PINK_DARK, cx, Y_TOPBAR + 29)

        p2_active = self.current_player == 1
        p2_col    = BLUE_BTN if p2_active else (200, 215, 235)
        p2        = pygame.Rect(SCREEN_WIDTH - 10 - bw, badge_y, bw, bh)
        draw_shadow_rect(screen, p2_col, p2, bh//2, shadow_offset=2)
        if p2_active:
            pygame.draw.rect(screen, BLUE_DARK, p2, 2, border_radius=bh//2)
        draw_text(screen, self.player_names[1], self.fonts['small'], WHITE,
                  p2.centerx, p2.centery)

    def _draw_stats_row(self, screen):
        cy  = Y_STATS + 17
        row = pygame.Rect(15, Y_STATS, SCREEN_WIDTH - 30, 34)
        draw_shadow_rect(screen, WHITE, row, 17, shadow_offset=2)

        wb = pygame.Rect(23, cy - 10, 22, 20)
        draw_rounded_rect(screen, PINK_MAIN, wb, 4)
        draw_text(screen, "W", self.fonts['tiny'], WHITE, wb.centerx, wb.centery)
        draw_text(screen, f"  {self.current_round}/{ROUNDS_2P}",
                  self.fonts['small'], BLACK, 80, cy)

        pygame.draw.line(screen, GRAY_LIGHT, (120, cy - 10), (120, cy + 10), 1)

        coins = self.scores[self.current_player]
        draw_text(screen, f"Coins: {coins}", self.fonts['small'], (160, 130, 0),
                  SCREEN_WIDTH//2, cy)

        pygame.draw.line(screen, GRAY_LIGHT, (260, cy - 10), (260, cy + 10), 1)

        elapsed   = min(time.time() - self.start_time, TIME_PER_WORD)
        remaining = int(TIME_PER_WORD - elapsed)
        t_col = (CORRECT_GREEN if remaining > 15
                 else YELLOW_BTN if remaining > 5 else WRONG_RED)
        draw_text(screen, f"{remaining}s", self.fonts['small'], t_col,
                  SCREEN_WIDTH - 40, cy)

    def _draw_timer_bar(self, screen):
        elapsed   = min(time.time() - self.start_time, TIME_PER_WORD)
        remaining = TIME_PER_WORD - elapsed
        progress  = remaining / TIME_PER_WORD
        bar = pygame.Rect(15, Y_TIMERBAR, SCREEN_WIDTH - 30, 8)
        pygame.draw.rect(screen, GRAY_LIGHT, bar, border_radius=4)
        if progress > 0:
            col = (CORRECT_GREEN if remaining > 15
                   else YELLOW_BTN if remaining > 5 else WRONG_RED)
            filled = pygame.Rect(15, Y_TIMERBAR, int((SCREEN_WIDTH - 30) * progress), 8)
            pygame.draw.rect(screen, col, filled, border_radius=4)

    def _draw_hint_box(self, screen):
        box = pygame.Rect(15, Y_HINT_BOX, SCREEN_WIDTH - 30, 44)
        draw_shadow_rect(screen, WHITE, box, 22, shadow_offset=2)
        text = f"HINT: {self.current_hint}" if self.hint_shown else "Click HINT for clue"
        col  = ORANGE_BTN if self.hint_shown else PINK_MAIN
        draw_text(screen, text, self.fonts['small'], col, SCREEN_WIDTH//2, box.centery)


class LetterTile2P:
    def __init__(self, letter, x, y, fonts, size=52, index=0):
        self.letter      = letter
        self.x, self.y   = x, y
        self.fonts       = fonts
        self.size        = size
        self.index       = index
        self.is_selected = False
        self.is_hovered  = False

    @property
    def rect(self):
        return pygame.Rect(self.x - self.size//2, self.y - self.size//2, self.size, self.size)

    def update(self, mp): self.is_hovered = self.rect.collidepoint(mp)
    def is_clicked(self, pos): return self.rect.collidepoint(pos)

    def draw(self, screen):
        col = GRAY if self.is_selected else (255, 235, 120) if self.is_hovered else TILE_YELLOW
        tc  = GRAY_DARK if self.is_selected else BLACK
        draw_shadow_rect(screen, col, self.rect, 10)
        pygame.draw.rect(screen, TILE_BORDER, self.rect, 2, border_radius=10)
        draw_text(screen, self.letter, self.fonts['large'], tc,
                  self.rect.centerx, self.rect.centery)


class AnswerSlot2P:
    def __init__(self, x, y, fonts, size=52):
        self.x, self.y  = x, y
        self.fonts      = fonts
        self.size       = size
        self.letter     = None
        self.tile_index = None
        self.is_correct = None

    @property
    def rect(self):
        return pygame.Rect(self.x - self.size//2, self.y - self.size//2, self.size, self.size)

    def is_clicked(self, pos): return self.rect.collidepoint(pos)

    def draw(self, screen):
        if   self.is_correct is True:  bg, bd, tc = CORRECT_GREEN, GREEN_DARK,         WHITE
        elif self.is_correct is False: bg, bd, tc = WRONG_RED,     (200, 80, 80),      WHITE
        elif self.letter:              bg, bd, tc = SLOT_BG,       SLOT_BORDER_FILLED, BLACK
        else:                          bg, bd, tc = SLOT_BG,       SLOT_BORDER_EMPTY,  GRAY
        draw_shadow_rect(screen, bg, self.rect, 10)
        pygame.draw.rect(screen, bd, self.rect, 2, border_radius=10)
        draw_text(screen, self.letter or "_", self.fonts['large'], tc,
                  self.rect.centerx, self.rect.centery)