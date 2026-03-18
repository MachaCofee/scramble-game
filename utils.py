import pygame
import os

# ── Background loading ────────────────────────────────────────
def load_background(filename, width, height):
    for ext in ['.png', '.jpg', '.jpeg']:
        path = filename + ext
        if os.path.exists(path):
            try:
                img = pygame.image.load(path).convert()
                return pygame.transform.scale(img, (width, height))
            except:
                pass
    return None

# ── Text drawing ──────────────────────────────────────────────
def draw_text(surface, text, font, color, x, y, centered=True):
    text_surface = font.render(str(text), True, color)
    rect = text_surface.get_rect()
    if centered:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(text_surface, rect)
    return rect

def draw_text_with_shadow(surface, text, font, color, shadow_color, x, y, offset=3):
    draw_text(surface, text, font, shadow_color, x + offset, y + offset)
    draw_text(surface, text, font, color, x, y)

# ── Shape drawing ─────────────────────────────────────────────
def draw_rounded_rect(surface, color, rect, radius=15):
    pygame.draw.rect(surface, color, rect, border_radius=radius)

def draw_rounded_rect_with_border(surface, bg_color, border_color, rect, radius=15, border_width=3):
    pygame.draw.rect(surface, bg_color, rect, border_radius=radius)
    pygame.draw.rect(surface, border_color, rect, border_width, border_radius=radius)

def draw_shadow_rect(surface, color, rect, radius=15, shadow_offset=4, shadow_alpha=80):
    shadow_rect = pygame.Rect(rect.x + shadow_offset, rect.y + shadow_offset,
                               rect.width, rect.height)
    shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
    pygame.draw.rect(shadow_surf, (0, 0, 0, shadow_alpha),
                     (0, 0, shadow_rect.width, shadow_rect.height), border_radius=radius)
    surface.blit(shadow_surf, shadow_rect.topleft)
    draw_rounded_rect(surface, color, rect, radius)

# ── Gradient ──────────────────────────────────────────────────
def draw_gradient_rect(surface, rect, color_top, color_bottom):
    for y in range(rect.height):
        ratio = y / rect.height
        r = int(color_top[0] * (1 - ratio) + color_bottom[0] * ratio)
        g = int(color_top[1] * (1 - ratio) + color_bottom[1] * ratio)
        b = int(color_top[2] * (1 - ratio) + color_bottom[2] * ratio)
        pygame.draw.line(surface, (r, g, b),
                         (rect.x, rect.y + y), (rect.x + rect.width, rect.y + y))

# ── Special effects ───────────────────────────────────────────
def draw_circle_badge(surface, text, font, bg_color, text_color, x, y, radius=25):
    pygame.draw.circle(surface, bg_color, (x, y), radius)
    pygame.draw.circle(surface, (0, 0, 0), (x, y), radius, 3)
    draw_text(surface, text, font, text_color, x, y)

def draw_decorative_square(surface, color, x, y, size, rotation=0):
    rect = pygame.Rect(x - size//2, y - size//2, size, size)
    square_surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(square_surf, (*color, 200), (0, 0, size, size), border_radius=8)
    pygame.draw.rect(square_surf, (0, 0, 0, 50), (0, 0, size, size), 2, border_radius=8)
    surface.blit(square_surf, rect.topleft)

# ── Font loading ──────────────────────────────────────────────
def get_font(size, bold=False):
    try:
        return pygame.font.SysFont('arial', size, bold=bold)
    except:
        return pygame.font.Font(None, size)

def load_all_fonts(scale=1.0):
    """
    Load all fonts. Pass scale factor for fullscreen support.
    Fonts will be scaled up proportionally.
    """
    from config import (FONT_SIZE_HUGE, FONT_SIZE_TITLE, FONT_SIZE_LARGE,
                        FONT_SIZE_MEDIUM, FONT_SIZE_NORMAL, FONT_SIZE_SMALL,
                        FONT_SIZE_TINY)

    def s(size):
        return max(8, int(size * scale))

    return {
        'huge':   get_font(s(FONT_SIZE_HUGE),   True),
        'title':  get_font(s(FONT_SIZE_TITLE),  True),
        'large':  get_font(s(FONT_SIZE_LARGE),  True),
        'medium': get_font(s(FONT_SIZE_MEDIUM), True),
        'normal': get_font(s(FONT_SIZE_NORMAL)),
        'small':  get_font(s(FONT_SIZE_SMALL)),
        'tiny':   get_font(s(FONT_SIZE_TINY)),
    }