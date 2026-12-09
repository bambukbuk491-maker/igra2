#Загрузка картинок и очистка фона
from collections import deque
import pygame
from config import (
    BASE_DIR,
    BG_FILENAME,
    PLAYER_FILENAME,
    ENEMY_FILENAME,
    COIN_FILENAME,
    AMMO_FILENAME,
    BOSS_FILENAME,
    PLAYER_W,
    PLAYER_H,
    ENEMY_SIZE,
    COIN_SIZE,
    AMMO_W,
    AMMO_H,
    BOSS_W,
    BOSS_H,
)


def remove_outer_bg(
    surface: pygame.Surface,
    dark_threshold: int = 55,
    light_threshold: int = 185,
    force_mode: str | None = None,
    strip_white_specks: bool = False,
) -> pygame.Surface:
    surf = surface.convert_alpha()
    w, h = surf.get_size()
    if w == 0 or h == 0:
        return surf

    mode = force_mode
    if mode is None:
        edge_vals = []
        for x in range(w):
            for y in (0, h - 1):
                r, g, b, a = surf.get_at((x, y))
                if a > 0:
                    edge_vals.append((r + g + b) / 3.0)
        for y in range(h):
            for x in (0, w - 1):
                r, g, b, a = surf.get_at((x, y))
                if a > 0:
                    edge_vals.append((r + g + b) / 3.0)

        if not edge_vals:
            return surf

        avg_edge = sum(edge_vals) / len(edge_vals)
        if avg_edge >= 175.0:
            mode = "light"
        elif avg_edge <= 65.0:
            mode = "dark"
        else:
            dark_cnt = sum(1 for v in edge_vals if v <= dark_threshold)
            light_cnt = sum(1 for v in edge_vals if v >= light_threshold)
            if dark_cnt > len(edge_vals) * 0.45:
                mode = "dark"
            elif light_cnt > len(edge_vals) * 0.45:
                mode = "light"
            else:
                return surf

    if mode == "light":
        def is_bg_pixel(rgba):
            r, g, b, a = rgba
            return a == 0 or min(r, g, b) >= light_threshold
    else:
        def is_bg_pixel(rgba):
            r, g, b, a = rgba
            if a == 0:
                return True
            if max(r, g, b) <= dark_threshold:
                return True
            if strip_white_specks and min(r, g, b) >= 200:
                return True
            return False

    visited = [[False] * w for _ in range(h)]
    queue = deque()

    for x in range(w):
        for y in (0, h - 1):
            if is_bg_pixel(surf.get_at((x, y))):
                visited[y][x] = True
                queue.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[y][x] and is_bg_pixel(surf.get_at((x, y))):
                visited[y][x] = True
                queue.append((x, y))

    while queue:
        cx, cy = queue.popleft()
        surf.set_at((cx, cy), (0, 0, 0, 0))
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                if is_bg_pixel(surf.get_at((nx, ny))):
                    visited[ny][nx] = True
                    queue.append((nx, ny))

    if strip_white_specks:
        for y in range(h):
            for x in range(w):
                r, g, b, a = surf.get_at((x, y))
                if a > 0 and min(r, g, b) >= 210:
                    near_edge = x <= 2 or y <= 2 or x >= w - 3 or y >= h - 3
                    near_alpha = False
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and surf.get_at((nx, ny))[3] == 0:
                            near_alpha = True
                            break
                    if near_edge or near_alpha:
                        surf.set_at((x, y), (0, 0, 0, 0))

    return surf


status_lines: list[str] = []


def load_bg():
    path = BASE_DIR / BG_FILENAME
    if not path.is_file():
        status_lines.append(f"ФОН: нет ({BG_FILENAME})")
        return None
    try:
        img = pygame.image.load(str(path)).convert()
        status_lines.append("ФОН: OK")
        return img
    except Exception as e:
        status_lines.append(f"ФОН: ошибка ({e})")
        return None


def load_sprite(
    label: str,
    filename: str,
    width: int,
    height: int,
    force_mode: str | None = None,
    dark_threshold: int = 55,
    light_threshold: int = 185,
    strip_white_specks: bool = False,
):
    path = BASE_DIR / filename
    if not path.is_file():
        status_lines.append(f"{label}: нет ({filename})")
        return None
    try:
        raw = pygame.image.load(str(path))
        surf = remove_outer_bg(
            raw,
            dark_threshold=dark_threshold,
            light_threshold=light_threshold,
            force_mode=force_mode,
            strip_white_specks=strip_white_specks,
        )
        status_lines.append(f"{label}: OK")
        return pygame.transform.smoothscale(surf, (width, height))
    except Exception as e:
        status_lines.append(f"{label}: ошибка ({e})")
        return None


def draw_fallback_ship(surface: pygame.Surface, x: int, y: int, w: int, h: int):
    pygame.draw.polygon(surface, (40, 175, 210), [
        (x + w // 2, y + int(h * 0.25)),
        (x + 2, y + int(h * 0.72)),
        (x + int(w * 0.22), y + int(h * 0.82)),
        (x + w - int(w * 0.22), y + int(h * 0.82)),
        (x + w - 2, y + int(h * 0.72)),
    ])
    pygame.draw.polygon(surface, (225, 240, 250), [
        (x + w // 2, y + 2),
        (x + int(w * 0.34), y + int(h * 0.85)),
        (x + w // 2, y + int(h * 0.75)),
        (x + int(w * 0.66), y + int(h * 0.85)),
    ])
    pygame.draw.ellipse(surface, (30, 140, 230), (x + int(w * 0.41), y + int(h * 0.28), int(w * 0.18), int(h * 0.24)))
    for offset_x in (int(w * 0.36), int(w * 0.56)):
        pygame.draw.rect(surface, (90, 110, 130), (x + offset_x, y + int(h * 0.78), int(w * 0.08), int(h * 0.1)))
        pygame.draw.polygon(surface, (70, 210, 255), [
            (x + offset_x, y + int(h * 0.88)),
            (x + offset_x + int(w * 0.04), y + h),
            (x + offset_x + int(w * 0.08), y + int(h * 0.88)),
        ])


raw_bg_image = load_bg()
player_image = load_sprite("ИГРОК", PLAYER_FILENAME, PLAYER_W, PLAYER_H, force_mode="dark", dark_threshold=55, strip_white_specks=True)
enemy_image = load_sprite("ВРАГ", ENEMY_FILENAME, ENEMY_SIZE, ENEMY_SIZE, force_mode="light", light_threshold=180)
coin_image = load_sprite("МОНЕТА", COIN_FILENAME, COIN_SIZE, COIN_SIZE, force_mode="light", light_threshold=185)
ammo_image = load_sprite("ПАТРОН", AMMO_FILENAME, AMMO_W, AMMO_H, force_mode="dark", dark_threshold=35)
boss_image = load_sprite("БОСС", BOSS_FILENAME, BOSS_W, BOSS_H, force_mode="light", light_threshold=210)
