import pygame
import sys

import config
from colors import* 
from utils import load_all_fonts
from splash_screen import SplashScreen
from game_screen import GameScreen
from name_entry_screen import NameEntryScreen
from game_screen_2p import GameScreen2P
from howto_screen import HowToScreen
from winner_screen import WinnerScreen
from music_manager import get_music_manager  
pygame.init()

_sfx   = get_music_manager()
_music = get_music_manager()  

info   = pygame.display.Info()
REAL_W = info.current_w
REAL_H = info.current_h

SCALE    = min(REAL_W / config.SCREEN_WIDTH, REAL_H / config.SCREEN_HEIGHT)
scaled_w = int(config.SCREEN_WIDTH  * SCALE)
scaled_h = int(config.SCREEN_HEIGHT * SCALE)
offset_x = (REAL_W - scaled_w) // 2
offset_y = (REAL_H - scaled_h) // 2

screen    = pygame.display.set_mode((REAL_W, REAL_H), pygame.FULLSCREEN)
pygame.display.set_caption(config.WINDOW_TITLE)
clock     = pygame.time.Clock()
fonts     = load_all_fonts(SCALE)
base_surf = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))


def _translate_mouse(event):
    if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
        rx, ry = event.pos
        bx = max(0, min(config.SCREEN_WIDTH  - 1, int((rx - offset_x) / SCALE)))
        by = max(0, min(config.SCREEN_HEIGHT - 1, int((ry - offset_y) / SCALE)))
        if event.type == pygame.MOUSEMOTION:
            return pygame.event.Event(event.type,
                                      pos=(bx, by), rel=event.rel, buttons=event.buttons)
        else:
            return pygame.event.Event(event.type,
                                      pos=(bx, by), button=event.button)
    return event


def main():
    current_screen = SplashScreen(fonts)
    _music.play('menu')  

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                if event.key == pygame.K_ESCAPE:
                    if isinstance(current_screen, SplashScreen):
                        running = False
                    else:
                        current_screen = SplashScreen(fonts)
                        _music.play('menu')  
                if event.key == pygame.K_m:
                    sfx_state   = _sfx.toggle()
                    music_state = _music.toggle()
                    print(f"[Sound] {'ON' if sfx_state else 'OFF'}")

            current_screen.handle_event(_translate_mouse(event))

        current_screen.update()
        current_screen.draw(base_surf)

        scaled = pygame.transform.smoothscale(base_surf, (scaled_w, scaled_h))
        screen.fill((0, 0, 0))
        screen.blit(scaled, (offset_x, offset_y))

        if hasattr(current_screen, 'next_screen') and current_screen.next_screen:
            ns = current_screen.next_screen

            if ns == "game_1player":
                current_screen = GameScreen(fonts, num_players=1)
                _music.play('game')           # ← game music

            elif ns == "game_2player":
                current_screen = NameEntryScreen(fonts)
                # stay on menu music during name entry

            elif ns == "game_2player_start":
                data = getattr(current_screen, 'next_screen_data', {})
                current_screen = GameScreen2P(fonts,
                                              data.get('name1', 'PLAYER 1'),
                                              data.get('name2', 'PLAYER 2'))
                _music.play('game')          

            elif ns == "winner_2p":
                data = getattr(current_screen, 'next_screen_data', {})
                current_screen = WinnerScreen(
                    fonts,
                    player_names  = data.get('names',        ['PLAYER 1', 'PLAYER 2']),
                    scores        = data.get('scores',        [0, 0]),
                    rounds_won    = data.get('rounds_won',    [0, 0]),
                    total_rounds  = data.get('total_rounds',  5),
                )
                _music.play('winner')         

            elif ns == "menu":
                _sfx.play('btn_click')
                current_screen = SplashScreen(fonts)
                _music.play('menu')          

            elif ns == "howto":
                current_screen = HowToScreen(fonts)
                # keep current music playing

            if hasattr(current_screen, 'next_screen'):
                current_screen.next_screen = None

        pygame.display.flip()
        clock.tick(config.FPS)

    _music.stop()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()