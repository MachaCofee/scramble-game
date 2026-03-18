import pygame
import random
import math
import time
import numpy as np
from colors import *
from config import *
from utils import *

PINK_MAIN   = (255, 160, 180)
PINK_DARK   = (220,  80, 130)
PINK_LIGHT  = (255, 210, 225)
PINK_GLOW   = (255, 100, 160)
PURPLE_BG1  = ( 25,   5,  45)
PURPLE_BG2  = ( 55,  10,  80)
GOLD        = (255, 215,   0)
GOLD_DARK   = (200, 150,   0)
ORANGE_FIRE = (255, 140,  40)
RED_FIRE    = (255,  60,  40)
BLUE_BTN    = ( 80, 190, 255)
BLUE_DARK   = ( 40, 130, 210)
CYAN_GLOW   = (150, 230, 255)
WHITE       = (255, 255, 255)

SR = 44100

def _to_snd(mono, vol=0.8):
    mono   = np.clip(mono * vol, -1, 1)
    data   = (mono * 32767).astype(np.int16)
    stereo = np.ascontiguousarray(np.column_stack([data, data]))
    return pygame.sndarray.make_sound(stereo)


def build_hooray_sound():
   
    dur = 1.4
    n   = int(SR * dur)
    t   = np.linspace(0, dur, n, endpoint=False)
    noise   = np.random.uniform(-1, 1, n)
    rise    = int(SR * 0.3)
    env     = np.zeros(n)
    env[:rise]  = np.linspace(0, 1, rise) ** 0.5
    env[rise:]  = np.linspace(1, 0.6, n - rise)
    formant  = np.sin(2 * np.pi * 800  * t) * 0.5
    formant += np.sin(2 * np.pi * 1200 * t) * 0.3
    formant += np.sin(2 * np.pi * 400  * t) * 0.4
    sweep_f  = np.linspace(300, 900, n)
    phase    = np.cumsum(2 * np.pi * sweep_f / SR)
    sweep    = np.sin(phase) * 0.3
    w = (noise * 0.3 + formant * 0.5 + sweep * 0.2) * env
    return _to_snd(w, vol=0.75)


def build_clap_sound():
    
    clap_dur = 0.08
    gap      = 0.18
    n_claps  = 5
    total    = gap * (n_claps - 1) + clap_dur + 0.1
    buf      = np.zeros(int(SR * total))
    for i in range(n_claps):
        s    = int(i * gap * SR)
        cn   = int(SR * clap_dur)
        tc   = np.linspace(0, clap_dur, cn)
        clap = np.random.uniform(-1, 1, cn)
        env  = np.exp(-np.linspace(0, 1, cn) * 18)
        thud = np.sin(2 * np.pi * 180 * tc) * np.exp(-tc * 40) * 0.5
        one  = thud + clap * env * 0.6
        vol_i= 0.6 + i * 0.08
        e    = min(s + cn, len(buf))
        buf[s:e] += one[:e - s] * vol_i
    return _to_snd(buf, vol=0.80)


def build_fanfare_sound():
   
    def nw(freq, dur, vol=0.5):
        n = int(SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        w  = np.sin(2 * np.pi * freq * t) * 0.6
        w += np.sin(2 * np.pi * freq * 2 * t) * 0.25
        w += np.sin(2 * np.pi * freq * 3 * t) * 0.10
        atk = int(SR * 0.01)
        env = np.ones(n)
        env[:atk] = np.linspace(0, 1, atk)
        env[-int(SR*0.06):] = np.linspace(1, 0, int(SR*0.06))
        return w * env * vol
    beat  = 0.12
    notes = [(523,beat),(659,beat),(784,beat),(523,beat*0.6),(784,beat*0.6),(1047,beat*2.5)]
    total = sum(d for _,d in notes) + 0.1
    buf   = np.zeros(int(SR * total))
    pos   = 0.0
    for freq, dur in notes:
        s = int(pos * SR)
        w = nw(freq, dur, 0.55)
        e = min(s + len(w), len(buf))
        buf[s:e] += w[:e-s]
        pos += dur
    return _to_snd(buf, vol=0.72)

class Star:
    def __init__(self):
        self.x     = random.randint(0, SCREEN_WIDTH)
        self.y     = random.randint(0, SCREEN_HEIGHT)
        self.size  = random.uniform(0.8, 2.5)
        self.phase = random.uniform(0, math.pi * 2)
        self.speed = random.uniform(0.03, 0.08)
    def update(self, elapsed):
        self.alpha = int(150 + 105 * math.sin(self.phase + elapsed * self.speed * 10))
    def draw(self, screen):
        s = pygame.Surface((6,6), pygame.SRCALPHA)
        pygame.draw.circle(s, (255,220,255,self.alpha), (3,3), max(1,int(self.size)))
        screen.blit(s, (int(self.x)-3, int(self.y)-3))


class SparkleParticle:
    COLS = [(255,160,200),(255,220,80),(255,100,160),(200,120,255),
            (255,180,100),(150,230,255),(255,255,150),(255,140,180)]
    def __init__(self):
        self.x     = random.randint(10, SCREEN_WIDTH-10)
        self.y     = random.randint(-60, -5)
        self.vx    = random.uniform(-1.8, 1.8)
        self.vy    = random.uniform(1.8, 4.5)
        self.color = random.choice(self.COLS)
        self.size  = random.randint(5, 13)
        self.rot   = random.uniform(0, 360)
        self.rot_v = random.uniform(-6, 6)
        self.alpha = 255
        self.shape = random.choice(['rect','circle','diamond'])
        self.wob   = random.uniform(0, math.pi*2)
        self.wob_s = random.uniform(0.04, 0.12)
    def update(self):
        self.wob += self.wob_s
        self.x   += self.vx + math.sin(self.wob) * 0.6
        self.y   += self.vy
        self.rot += self.rot_v
        self.vy  += 0.06
        if self.y > SCREEN_HEIGHT - 60:
            self.alpha = max(0, self.alpha - 10)
        return self.alpha > 0 and self.y < SCREEN_HEIGHT + 20
    def draw(self, screen):
        sz = self.size
        s  = pygame.Surface((sz*2+4, sz*2+4), pygame.SRCALPHA)
        c  = (*self.color, self.alpha)
        cx, cy = sz+2, sz+2
        if self.shape == 'circle':
            pygame.draw.circle(s, c, (cx, cy), sz)
        elif self.shape == 'rect':
            rot = math.radians(self.rot)
            pts = [(-sz,-sz//2),(sz,-sz//2),(sz,sz//2),(-sz,sz//2)]
            pts = [(cx+p[0]*math.cos(rot)-p[1]*math.sin(rot),
                    cy+p[0]*math.sin(rot)+p[1]*math.cos(rot)) for p in pts]
            pygame.draw.polygon(s, c, pts)
        else:
            rot = math.radians(self.rot)
            pts = [(cx,cy-sz),(cx+sz,cy),(cx,cy+sz),(cx-sz,cy)]
            pts = [(cx+(p[0]-cx)*math.cos(rot)-(p[1]-cy)*math.sin(rot),
                    cy+(p[0]-cx)*math.sin(rot)+(p[1]-cy)*math.cos(rot)) for p in pts]
            pygame.draw.polygon(s, c, pts)
        screen.blit(s, (int(self.x)-sz-2, int(self.y)-sz-2))


class FireParticle:
    def __init__(self, x, y):
        self.x    = x + random.uniform(-15, 15)
        self.y    = y + random.uniform(-10, 10)
        angle     = random.uniform(-math.pi*0.8, -math.pi*0.2)
        speed     = random.uniform(2, 7)
        self.vx   = math.cos(angle) * speed * random.uniform(0.5, 1.5)
        self.vy   = math.sin(angle) * speed
        self.life = 1.0
        self.decay= random.uniform(0.025, 0.055)
        self.size = random.randint(4, 10)
        self.color= random.choice([(255,220,80),(255,160,40),(255,80,30),(255,200,100)])
    def update(self):
        self.x   += self.vx
        self.y   += self.vy
        self.vy  += 0.15
        self.vx  *= 0.97
        self.life -= self.decay
        return self.life > 0
    def draw(self, screen):
        alpha = int(self.life * 255)
        sz    = max(1, int(self.size * self.life))
        s     = pygame.Surface((sz*2, sz*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (sz, sz), sz)
        screen.blit(s, (int(self.x)-sz, int(self.y)-sz))


class FloatingTile:
    def __init__(self, letter, x, y, color):
        self.letter = letter
        self.x      = float(x)
        self.y      = float(y)
        self.color  = color
        self.vx     = random.uniform(-1.5, 1.5)
        self.vy     = random.uniform(-2.5, -0.5)
        self.rot    = random.uniform(0, 360)
        self.rot_v  = random.uniform(-4, 4)
        self.alpha  = 255
        self.size   = random.randint(36, 48)
    def update(self):
        self.x   += self.vx
        self.y   += self.vy
        self.vy  += 0.04
        self.rot += self.rot_v
        self.alpha = max(0, self.alpha - 2)
        return self.alpha > 30
    def draw(self, screen, font):
        sz = self.size
        s  = pygame.Surface((sz+8, sz+8), pygame.SRCALPHA)
        pygame.draw.rect(s, (*self.color, self.alpha), (0,0,sz+8,sz+8), border_radius=8)
        pygame.draw.rect(s, (255,255,255,min(self.alpha,200)), (0,0,sz+8,sz+8), 2, border_radius=8)
        txt = font.render(self.letter, True, WHITE)
        txt.set_alpha(self.alpha)
        s.blit(txt, txt.get_rect(center=(sz//2+4, sz//2+4)))
        rotated = pygame.transform.rotate(s, self.rot)
        r       = rotated.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(rotated, r)

def _draw_rocket(screen, cx, cy, scale=1.0):
    """Pink rocket like reference image."""
    s  = pygame.Surface((160, 160), pygame.SRCALPHA)
    sc = scale
    rx, ry = 80, 80

    # Body
    body = [(rx, ry-int(48*sc)), (rx+int(20*sc), ry+int(22*sc)),
            (rx, ry+int(38*sc)), (rx-int(20*sc), ry+int(22*sc))]
    pygame.draw.polygon(s, PINK_MAIN, body)
    pygame.draw.polygon(s, PINK_DARK, body, 2)

    # Nose cone
    nose = [(rx, ry-int(58*sc)), (rx+int(12*sc), ry-int(38*sc)),
            (rx-int(12*sc), ry-int(38*sc))]
    pygame.draw.polygon(s, PINK_DARK, nose)

    # Window
    pygame.draw.circle(s, (210,240,255), (rx, ry-int(16*sc)), int(9*sc))
    pygame.draw.circle(s, WHITE,         (rx, ry-int(16*sc)), int(9*sc), 2)
    # Window shine
    pygame.draw.circle(s, WHITE, (rx-int(3*sc), ry-int(20*sc)), int(3*sc))

    # Left fin
    lf = [(rx-int(20*sc), ry+int(12*sc)), (rx-int(36*sc), ry+int(38*sc)),
          (rx-int(12*sc), ry+int(30*sc))]
    pygame.draw.polygon(s, PINK_DARK, lf)

    # Right fin
    rf = [(rx+int(20*sc), ry+int(12*sc)), (rx+int(36*sc), ry+int(38*sc)),
          (rx+int(12*sc), ry+int(30*sc))]
    pygame.draw.polygon(s, PINK_DARK, rf)

    # Flame outer
    fl = [(rx, ry+int(38*sc)), (rx+int(10*sc), ry+int(58*sc)),
          (rx, ry+int(46*sc)), (rx-int(10*sc), ry+int(58*sc))]
    pygame.draw.polygon(s, ORANGE_FIRE, fl)

    # Flame inner
    fl2 = [(rx, ry+int(39*sc)), (rx+int(5*sc), ry+int(50*sc)),
           (rx, ry+int(43*sc)), (rx-int(5*sc), ry+int(50*sc))]
    pygame.draw.polygon(s, (255, 245, 110), fl2)

    screen.blit(s, s.get_rect(center=(cx, cy)))


def _draw_glow(screen, cx, cy, radius, alpha, color=(255,140,60)):
    for r in range(int(radius), 0, -10):
        a   = int(alpha * (r/radius) * 0.55)
        ratio = r/radius
        rc  = (int(color[0]*ratio), int(color[1]*ratio*0.5), int(color[2]*(1-ratio)*0.3))
        su  = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        pygame.draw.circle(su, (*rc, a), (r,r), r)
        screen.blit(su, (cx-r, cy-r))


def _draw_shield(screen, cx, cy, scale=1.0, alpha=160):
    w = int(130*scale)
    h = int(150*scale)
    s = pygame.Surface((w+20, h+20), pygame.SRCALPHA)
    pts = [(10,10),(w+10,10),(w+10,h//2+10),(w//2+10,h+10),(10,h//2+10)]
    pygame.draw.polygon(s, (180,100,210, alpha), pts)
    pygame.draw.polygon(s, (230,160,255, min(255,alpha+50)), pts, 3)
    screen.blit(s, (cx-w//2-10, cy-h//2-10))

class WinnerScreen:
    def __init__(self, fonts, player_names, scores, rounds_won, total_rounds=None):
        self.fonts        = fonts
        self.player_names = player_names
        self.scores       = scores
        self.rounds_won   = rounds_won
        self.total_rounds = total_rounds if total_rounds is not None else TOTAL_ROUNDS
        self.next_screen  = None

        if scores[0] > scores[1]:
            self.winner_idx  = 0
            self.winner_name = player_names[0]
            self.is_draw     = False
        elif scores[1] > scores[0]:
            self.winner_idx  = 1
            self.winner_name = player_names[1]
            self.is_draw     = False
        else:
            self.winner_idx  = -1
            self.winner_name = "DRAW"
            self.is_draw     = True

        self.high_score = max(scores)

        self._snd_hooray  = None
        self._snd_clap    = None
        self._snd_fanfare = None
        try:
            self._snd_fanfare = build_fanfare_sound()
            self._snd_clap    = build_clap_sound()
            self._snd_hooray  = build_hooray_sound()
            self._snd_fanfare.play()
            # Clap after 0.3s, hooray after 0.7s
            pygame.time.set_timer(pygame.USEREVENT + 10, 300, loops=1)
            pygame.time.set_timer(pygame.USEREVENT + 11, 700, loops=1)
        except Exception as e:
            print(f"[WinnerSound] {e}")

        # ── Stars ──
        self.stars = [Star() for _ in range(130)]

        # ── Particles ──
        self.sparkles    = []
        self.fire_parts  = []
        self.float_tiles = []

        for _ in range(90):
            p   = SparkleParticle()
            p.y = random.randint(-200, SCREEN_HEIGHT//2)
            self.sparkles.append(p)

        # Initial floating letter tiles
        cx = SCREEN_WIDTH // 2
        for ltr, col, off in [
            ('W', PINK_MAIN,  (-90, -40)),
            ('O', (220,100,255), (80, -50)),
            ('R', PINK_DARK,  (-60,  30)),
            ('D', (255,180,60),(70,  20)),
        ]:
            self.float_tiles.append(FloatingTile(ltr, cx+off[0], 270+off[1], col))

        # ── Animation state ──
        self.time_start    = time.time()
        self.phase         = "burst"
        self.reveal_alpha  = 0
        self.title_scale   = 0.0
        self.rocket_bounce = 0.0
        self._sparkle_tmr  = 0
        self._fire_tmr     = 0
        self._tile_tmr     = 0

        # ── Buttons (bottom, like reference) ──
        self.menu_btn      = pygame.Rect(20, SCREEN_HEIGHT-88, 155, 58)
        self.playagain_btn = pygame.Rect(SCREEN_WIDTH-175, SCREEN_HEIGHT-88, 155, 58)
        self.hovered_btn   = None

    # ── Events ─────────────────────────────────────────────────
    def handle_event(self, event):
        # Delayed sound triggers
        if event.type == pygame.USEREVENT + 10:
            if self._snd_clap:   self._snd_clap.play()
        if event.type == pygame.USEREVENT + 11:
            if self._snd_hooray: self._snd_hooray.play()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.menu_btn.collidepoint(event.pos):
                self.next_screen = "menu"
            elif self.playagain_btn.collidepoint(event.pos):
                self.next_screen = "menu"

    # ── Update ─────────────────────────────────────────────────
    def update(self):
        elapsed = time.time() - self.time_start
        mp      = pygame.mouse.get_pos()

        if   self.menu_btn.collidepoint(mp):      self.hovered_btn = "menu"
        elif self.playagain_btn.collidepoint(mp): self.hovered_btn = "playagain"
        else:                                     self.hovered_btn = None

        # Phase transitions
        if self.phase == "burst" and elapsed > 0.4:
            self.phase = "reveal"
        if self.phase == "reveal":
            self.reveal_alpha = min(255, self.reveal_alpha + 7)
            self.title_scale  = min(1.0, self.title_scale + 0.05)
            if self.reveal_alpha >= 255:
                self.phase = "idle"
        if self.phase == "idle":
            self.rocket_bounce = math.sin(elapsed * 2.5) * 8

        # Stars
        for st in self.stars:
            st.update(elapsed)

        # Sparkle rain
        self._sparkle_tmr += 1
        if self._sparkle_tmr >= 2:
            self._sparkle_tmr = 0
            self.sparkles.append(SparkleParticle())

        # Fire
        self._fire_tmr += 1
        if self._fire_tmr >= 3:
            self._fire_tmr = 0
            cx = SCREEN_WIDTH // 2
            cy = int(270 + self.rocket_bounce)
            for _ in range(3):
                self.fire_parts.append(FireParticle(cx, cy+20))

        # Tile respawn
        self._tile_tmr += 1
        if self._tile_tmr >= 80:
            self._tile_tmr = 0
            ltr  = random.choice(['W','O','R','D','S','!'])
            cols = [PINK_MAIN, PINK_DARK, (220,100,255), PINK_GLOW, (255,200,80)]
            cx   = SCREEN_WIDTH // 2
            ang  = random.uniform(0, math.pi*2)
            dist = random.randint(50, 120)
            self.float_tiles.append(FloatingTile(
                ltr, cx+math.cos(ang)*dist, 270+math.sin(ang)*60,
                random.choice(cols)
            ))

        self.sparkles   = [p for p in self.sparkles   if p.update()]
        self.fire_parts = [p for p in self.fire_parts if p.update()]
        self.float_tiles= [p for p in self.float_tiles if p.update()]

    # ── Draw ───────────────────────────────────────────────────
    def draw(self, screen):
        cx = SCREEN_WIDTH // 2

        # 1. Deep space gradient background
        draw_gradient_rect(screen,
                           pygame.Rect(0,0,SCREEN_WIDTH,SCREEN_HEIGHT),
                           PURPLE_BG1, PURPLE_BG2)

        # 2. Twinkling stars
        for st in self.stars:
            st.draw(screen)

        # 3. Nebula colour blobs
        for gx,gy,gr,gc in [(70,180,110,(130,30,160)),(300,480,85,(160,30,120)),
                             (160,640,95,(70,15,140)),(340,120,75,(140,50,190))]:
            nb = pygame.Surface((gr*2,gr*2), pygame.SRCALPHA)
            pygame.draw.circle(nb, (*gc, 50), (gr,gr), gr)
            screen.blit(nb, (gx-gr, gy-gr))

        # 4. Confetti sparkles
        for p in self.sparkles:
            p.draw(screen)

        # 5. "WINNER" or "DRAW" title
        if self.title_scale > 0:
            label   = "DRAW" if self.is_draw else "WINNER"
            t_color = PINK_LIGHT if self.is_draw else GOLD
            # Shadow
            sh = self.fonts['huge'].render(label, True, PINK_DARK)
            if self.title_scale < 1.0:
                nw = max(1, int(sh.get_width()  * self.title_scale))
                nh = max(1, int(sh.get_height() * self.title_scale))
                sh = pygame.transform.smoothscale(sh, (nw, nh))
            sh.set_alpha(self.reveal_alpha)
            screen.blit(sh, sh.get_rect(center=(cx+3, 75+3)))
            # Main
            ts = self.fonts['huge'].render(label, True, t_color)
            if self.title_scale < 1.0:
                nw = max(1, int(ts.get_width()  * self.title_scale))
                nh = max(1, int(ts.get_height() * self.title_scale))
                ts = pygame.transform.smoothscale(ts, (nw, nh))
            ts.set_alpha(self.reveal_alpha)
            screen.blit(ts, ts.get_rect(center=(cx, 75)))

        # 6. Explosion glow
        rocket_y = int(270 + self.rocket_bounce)
        _draw_glow(screen, cx, rocket_y, 115,
                   min(180, self.reveal_alpha), color=(255,120,60))

        # 7. Shield badge
        _draw_shield(screen, cx, rocket_y, scale=1.25,
                     alpha=min(155, self.reveal_alpha))

        # 8. Fire particles
        for fp in self.fire_parts:
            fp.draw(screen)

        # 9. Pink rocket
        _draw_rocket(screen, cx, rocket_y, scale=1.0)

        # 10. Floating letter tiles
        for ft in self.float_tiles:
            ft.draw(screen, self.fonts['medium'])

        # 11. Info card
        self._draw_info_card(screen, cx)

        # 12. Buttons
        self._draw_btn(screen, self.menu_btn, "Menu",
                       BLUE_DARK if self.hovered_btn=="menu" else BLUE_BTN)
        self._draw_btn(screen, self.playagain_btn, "Play again",
                       (35,155,75) if self.hovered_btn=="playagain" else (55,185,95))

    # ── Info Card ──────────────────────────────────────────────
    def _draw_info_card(self, screen, cx):
        alpha  = min(255, self.reveal_alpha)
        if alpha < 10: return

        card_w = SCREEN_WIDTH - 40
        card_h = 90
        card_x = 20
        card_y = SCREEN_HEIGHT - 210

        # Frosted blue card
        cs = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        pygame.draw.rect(cs, (55,135,215, min(alpha,195)),
                         (0,0,card_w,card_h), border_radius=18)
        pygame.draw.rect(cs, (160,215,255, min(alpha,155)),
                         (0,0,card_w,card_h), 2, border_radius=18)
        screen.blit(cs, (card_x, card_y))

        # Trophy circle
        tcx = card_x + 48
        tcy = card_y + card_h // 2
        tc  = pygame.Surface((56,56), pygame.SRCALPHA)
        pygame.draw.circle(tc, (255,200,40, min(alpha,175)), (28,28), 28)
        screen.blit(tc, (tcx-28, tcy-28))
        ti  = self.fonts['medium'].render("🏆", True, GOLD)
        ti.set_alpha(alpha)
        screen.blit(ti, ti.get_rect(center=(tcx, tcy)))

        # Winner name
        name_surf = self.fonts['medium'].render(self.winner_name, True, WHITE)
        name_surf.set_alpha(alpha)
        screen.blit(name_surf, name_surf.get_rect(midleft=(card_x+85, card_y+card_h//2-13)))

        # Score
        lbl = self.fonts['small'].render("HIGH SCORE:", True, CYAN_GLOW)
        val = self.fonts['small'].render(f"  {self.high_score}", True, GOLD)
        lbl.set_alpha(alpha); val.set_alpha(alpha)
        ry2 = card_y + card_h//2 + 14
        screen.blit(lbl, lbl.get_rect(midleft=(card_x+85, ry2)))
        screen.blit(val, val.get_rect(midleft=(card_x+85+lbl.get_width(), ry2)))

        # Draw note — show both scores
        if self.is_draw:
            note = self.fonts['tiny'].render(
                f"{self.player_names[0]}: {self.scores[0]}  |  "
                f"{self.player_names[1]}: {self.scores[1]}", True, PINK_LIGHT)
            note.set_alpha(min(alpha, 180))
            screen.blit(note, note.get_rect(center=(cx, card_y + card_h + 15)))

    # ── Button ─────────────────────────────────────────────────
    def _draw_btn(self, screen, rect, text, color):
        alpha = min(255, self.reveal_alpha)
        sh    = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(sh, (0,0,0,55), (3,3,rect.w,rect.h), border_radius=28)
        screen.blit(sh, rect.topleft)
        bs = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(bs, (*color, min(alpha,225)), (0,0,rect.w,rect.h), border_radius=28)
        pygame.draw.rect(bs, (255,255,255,min(alpha,90)), (0,0,rect.w,rect.h), 2, border_radius=28)
        screen.blit(bs, rect.topleft)
        ts = self.fonts['small'].render(text, True, WHITE)
        ts.set_alpha(alpha)
        screen.blit(ts, ts.get_rect(center=rect.center))