#Интерфейс, ракеты, магазин и экран Game Over.
import math
import pygame
from config import (
    WHITE,
    GOLD,
    SHOP_BG,
    MISSILE_BODY_COLOR,
    MISSILE_FLAME_COLOR,
)

hud_font = pygame.font.SysFont("Arial", 20, bold=True)
small_font = pygame.font.SysFont("Arial", 14, bold=True)
large_font = pygame.font.SysFont("Arial", 40, bold=True)


def draw_homing_missile(surface: pygame.Surface, missile: dict):
    x = missile["x"]
    y = missile["y"]
    angle = math.atan2(missile["vy"], missile["vx"])
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    def rot_pt(lx: float, ly: float) -> tuple[int, int]:
        return int(x + lx * cos_a - ly * sin_a), int(y + lx * sin_a + ly * cos_a)

    pygame.draw.polygon(surface, MISSILE_FLAME_COLOR, [rot_pt(-9, -3), rot_pt(-17, 0), rot_pt(-9, 3)])
    pygame.draw.polygon(surface, MISSILE_BODY_COLOR, [
        rot_pt(11, 0),
        rot_pt(-4, -5),
        rot_pt(-9, -3),
        rot_pt(-9, 3),
        rot_pt(-4, 5),
    ])
    pygame.draw.circle(surface, WHITE, rot_pt(4, 0), 2)


def draw_hud(surface: pygame.Surface, screen_w: int, screen_h: int, score: int, high_score: int, money: int, ammo: int, status_lines: list[str]):
    score_text = hud_font.render(
        f"Очки: {score} | Рекорд: {high_score} | Деньги: ${money} | Патроны: {ammo}",
        True,
        WHITE,
    )
    surface.blit(score_text, (20, 20))

    hint_text = hud_font.render("Нажми [Q] — Магазин | [Пробел] — Стрелять | [F11] — Полный экран", True, (180, 180, 200))
    surface.blit(hint_text, (20, 50))

    for idx, line in enumerate(status_lines):
        color = (130, 255, 130) if line.endswith("OK") else (255, 110, 110)
        st_surf = small_font.render(line, True, color)
        surface.blit(st_surf, (20, screen_h - 125 + idx * 18))


def draw_shop(surface: pygame.Surface, screen_w: int, screen_h: int, weapon_level: int, speed_level: int, shield_active: bool):
    overlay = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    surface.blit(overlay, (0, 0))

    shop_w, shop_h = 420, 400
    shop_x = screen_w // 2 - shop_w // 2
    shop_y = screen_h // 2 - shop_h // 2
    shop_box = pygame.Rect(shop_x, shop_y, shop_w, shop_h)
    pygame.draw.rect(surface, SHOP_BG, shop_box, border_radius=10)
    pygame.draw.rect(surface, WHITE, shop_box, 2, border_radius=10)

    title = hud_font.render("МАГАЗИН УЛУЧШЕНИЙ", True, WHITE)
    surface.blit(title, (screen_w // 2 - title.get_width() // 2, shop_y + 30))

    w_status = f"Уровень: {weapon_level}/3 (Макс)" if weapon_level >= 3 else "[1] Улучшить пушку — $50"
    s_status = f"Уровень: {speed_level}/3 (Макс)" if speed_level >= 3 else "[2] Скорость корабля — $30"
    sh_status = "Щит куплен!" if shield_active else "[3] Энергощит — $100"

    surface.blit(hud_font.render(w_status, True, WHITE), (shop_x + 30, shop_y + 100))
    surface.blit(hud_font.render(s_status, True, WHITE), (shop_x + 30, shop_y + 160))
    surface.blit(hud_font.render(sh_status, True, WHITE), (shop_x + 30, shop_y + 220))

    close_hint = hud_font.render("Нажмите [Q] для возврата", True, (150, 150, 170))
    surface.blit(close_hint, (screen_w // 2 - close_hint.get_width() // 2, shop_y + 330))


def draw_game_over(surface: pygame.Surface, screen_w: int, screen_h: int, score: int, high_score: int, new_record: bool):
    overlay = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surface.blit(overlay, (0, 0))

    over_text = large_font.render("ИГРА ОКОНЧЕНА", True, (255, 90, 90))
    stats_text = hud_font.render(f"Очки: {score}   |   Рекорд: {high_score}", True, WHITE)
    restart_text = hud_font.render("Нажмите ПРОБЕЛ для перезапуска", True, WHITE)

    surface.blit(over_text, (screen_w // 2 - over_text.get_width() // 2, screen_h // 2 - 75))
    surface.blit(stats_text, (screen_w // 2 - stats_text.get_width() // 2, screen_h // 2 - 15))

    if new_record:
        rec_text = hud_font.render("НОВЫЙ РЕКОРД!", True, GOLD)
        surface.blit(rec_text, (screen_w // 2 - rec_text.get_width() // 2, screen_h // 2 + 20))
        surface.blit(restart_text, (screen_w // 2 - restart_text.get_width() // 2, screen_h // 2 + 60))
    else:
        surface.blit(restart_text, (screen_w // 2 - restart_text.get_width() // 2, screen_h // 2 + 30))
