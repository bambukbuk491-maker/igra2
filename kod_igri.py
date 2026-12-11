import pygame
import random
import sys
import math
import json
from pathlib import Path
from collections import deque

# Инициализация.
pygame.init()
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
fullscreen = True


def create_display(is_fullscreen: bool):
    global SCREEN_WIDTH, SCREEN_HEIGHT
    if is_fullscreen:
        info = pygame.display.Info()
        SCREEN_WIDTH = info.current_w
        SCREEN_HEIGHT = info.current_h
        return pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
    else:
        SCREEN_WIDTH = 800
        SCREEN_HEIGHT = 600
        return pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))


screen = create_display(fullscreen)
pygame.display.set_caption("ИГРА С БОССАМИ")
clock = pygame.time.Clock()

# Цвета
BG_COLOR = (15, 15, 25)
PLAYER_COLOR = (0, 230, 180)
BULLET_COLOR = (255, 255, 100)
METEOR_COLOR = (220, 60, 60)
COIN_COLOR = (255, 215, 0)
AMMO_COLOR = (50, 150, 255)
BOSS_COLOR = (255, 100, 255)
MISSILE_BODY_COLOR = (255, 70, 70)
MISSILE_FLAME_COLOR = (255, 190, 50)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)
SHOP_BG = (30, 35, 50)

# Размеры объектов
PLAYER_W = 148
PLAYER_H = 104
ENEMY_SIZE = 48
COIN_SIZE = 30
AMMO_W = 36
AMMO_H = 26
BOSS_W = 120
BOSS_H = 110

# Имена файлов в папке скрипта
BASE_DIR = Path(__file__).resolve().parent
BG_FILENAME = "photo_2026-12-07_13-59-21.jpg"
PLAYER_FILENAME = "photo_2026-12-07_13-59-12.jpg"
ENEMY_FILENAME = "photo_2026-12-07_13-59-17.jpg"
COIN_FILENAME = "photo_2026-12-07_13-59-19.jpg"
AMMO_FILENAME = "photo_2026-12-07_13-59-15.jpg"
BOSS_FILENAME = "images.jpg"
HIGHSCORE_PATH = BASE_DIR / "highscore.json"


def load_high_score() -> int:
    if not HIGHSCORE_PATH.is_file():
        return 0
    try:
        data = json.loads(HIGHSCORE_PATH.read_text(encoding="utf-8"))
        return max(0, int(data.get("high_score", 0)))
    except Exception:
        return 0


def save_high_score(value: int) -> None:
    try:
        HIGHSCORE_PATH.write_text(
            json.dumps({"high_score": int(value)}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass


high_score = load_high_score()
new_record_achieved = False


def remove_outer_bg(
    surface: pygame.Surface,
    dark_threshold: int = 55,
    light_threshold: int = 185,
    force_mode: str | None = None,
    strip_white_specks: bool = False,
) -> pygame.Surface:
    """
    Убирает внешний фон от краёв изображения через BFS-заливку,
    не затрагивая внутренние детали спрайта.
    """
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


STATUS_LINES: list[str] = []


def load_bg():
    path = BASE_DIR / BG_FILENAME
    if not path.is_file():
        STATUS_LINES.append(f"ФОН: нет ({BG_FILENAME})")
        return None
    try:
        img = pygame.image.load(str(path)).convert()
        STATUS_LINES.append("ФОН: OK")
        return img
    except Exception as e:
        STATUS_LINES.append(f"ФОН: ошибка ({e})")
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
        STATUS_LINES.append(f"{label}: нет ({filename})")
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
        STATUS_LINES.append(f"{label}: OK")
        return pygame.transform.smoothscale(surf, (width, height))
    except Exception as e:
        STATUS_LINES.append(f"{label}: ошибка ({e})")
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


def draw_homing_missile(surface: pygame.Surface, missile: dict):
    x = missile["x"]
    y = missile["y"]
    vx = missile["vx"]
    vy = missile["vy"]
    angle = math.atan2(vy, vx)
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    def rot_pt(lx: float, ly: float) -> tuple[int, int]:
        rx = x + lx * cos_a - ly * sin_a
        ry = y + lx * sin_a + ly * cos_a
        return int(rx), int(ry)

    flame = [rot_pt(-9, -3), rot_pt(-17, 0), rot_pt(-9, 3)]
    pygame.draw.polygon(surface, MISSILE_FLAME_COLOR, flame)

    body = [
        rot_pt(11, 0),
        rot_pt(-4, -5),
        rot_pt(-9, -3),
        rot_pt(-9, 3),
        rot_pt(-4, 5),
    ]
    pygame.draw.polygon(surface, MISSILE_BODY_COLOR, body)
    pygame.draw.circle(surface, WHITE, rot_pt(4, 0), 2)


raw_bg_image = load_bg()
player_image = load_sprite(
    "ИГРОК",
    PLAYER_FILENAME,
    PLAYER_W,
    PLAYER_H,
    force_mode="dark",
    dark_threshold=55,
    strip_white_specks=True,
)
enemy_image = load_sprite(
    "ВРАГ",
    ENEMY_FILENAME,
    ENEMY_SIZE,
    ENEMY_SIZE,
    force_mode="light",
    light_threshold=180,
)
coin_image = load_sprite(
    "МОНЕТА",
    COIN_FILENAME,
    COIN_SIZE,
    COIN_SIZE,
    force_mode="light",
    light_threshold=185,
)
ammo_image = load_sprite(
    "ПАТРОН",
    AMMO_FILENAME,
    AMMO_W,
    AMMO_H,
    force_mode="dark",
    dark_threshold=35,
)
boss_image = load_sprite(
    "БОСС",
    BOSS_FILENAME,
    BOSS_W,
    BOSS_H,
    force_mode="light",
    light_threshold=210,
)

bg_image = None


def update_background():
    global bg_image
    if raw_bg_image is not None:
        bg_image = pygame.transform.scale(raw_bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
    else:
        bg_image = None


def sync_high_score():
    global high_score, new_record_achieved
    if score > high_score:
        high_score = score
        new_record_achieved = True
        save_high_score(high_score)


def start_boss_fight(milestone: int):
    global boss_active, boss_tier, boss_max_hp, boss_hp, boss_x, boss_y, boss_direction, boss_shoot_timer, last_boss_score
    last_boss_score = milestone
    boss_active = True
    boss_tier = max(1, milestone // 500)
    boss_max_hp = boss_tier * 120
    boss_hp = boss_max_hp
    boss_x = SCREEN_WIDTH // 2 - BOSS_W // 2
    boss_y = 75
    boss_direction = 3
    boss_shoot_timer = 45
    meteors.clear()
    coins.clear()
    ammo_boxes.clear()
    boss_bullets.clear()


def reset_game():
    global player_x, player_y, player_speed, bullets, meteors, coins, ammo_boxes, boss_bullets
    global score, money, ammo, spawn_timer, score_tick_timer, game_over, in_shop
    global weapon_level, speed_level, shield_active
    global boss_active, boss_hp, boss_max_hp, boss_x, boss_y, boss_direction, boss_shoot_timer, last_boss_score
    global new_record_achieved

    player_x = SCREEN_WIDTH // 2 - PLAYER_W // 2
    player_y = SCREEN_HEIGHT - PLAYER_H - 20
    player_speed = 7
    bullets = []
    meteors = []
    coins = []
    ammo_boxes = []
    boss_bullets = []

    score = 0
    money = 0
    ammo = 0
    spawn_timer = 0
    score_tick_timer = 0
    game_over = False
    in_shop = False
    new_record_achieved = False

    weapon_level = 1
    speed_level = 1
    shield_active = False

    boss_active = False
    boss_hp = 100
    boss_max_hp = 100
    boss_x = SCREEN_WIDTH // 2 - BOSS_W // 2
    boss_y = 75
    boss_direction = 3
    boss_shoot_timer = 0
    last_boss_score = 0


update_background()
reset_game()

hud_font = pygame.font.SysFont("Arial", 20, bold=True)
small_font = pygame.font.SysFont("Arial", 14, bold=True)
large_font = pygame.font.SysFont("Arial", 40, bold=True)

# Главный игровой цикл
running = True
while running:
    if bg_image is not None:
        screen.blit(bg_image, (0, 0))
    else:
        screen.fill(BG_COLOR)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_F11:
                old_w, old_h = SCREEN_WIDTH, SCREEN_HEIGHT
                fullscreen = not fullscreen
                screen = create_display(fullscreen)
                update_background()
                if old_w > 0 and old_h > 0:
                    scale_x = SCREEN_WIDTH / old_w
                    scale_y = SCREEN_HEIGHT / old_h
                    player_x = max(10, min(SCREEN_WIDTH - PLAYER_W - 10, int(player_x * scale_x)))
                    player_y = max(10, min(SCREEN_HEIGHT - PLAYER_H - 10, int(player_y * scale_y)))
                    boss_x = max(50, min(SCREEN_WIDTH - BOSS_W - 50, int(boss_x * scale_x)))
            if game_over and event.key == pygame.K_SPACE:
                reset_game()

            if not game_over and not boss_active and (event.key == pygame.K_q or event.key == pygame.K_b):
                in_shop = not in_shop

            if in_shop:
                if event.key == pygame.K_1 and money >= 50 and weapon_level < 3:
                    money -= 50
                    weapon_level += 1
                elif event.key == pygame.K_2 and money >= 30 and speed_level < 3:
                    money -= 30
                    speed_level += 1
                    player_speed += 2
                elif event.key == pygame.K_3 and money >= 100 and not shield_active:
                    money -= 100
                    shield_active = True

            if not game_over and not in_shop and event.key == pygame.K_SPACE:
                shots_cost = weapon_level
                center_x = player_x + PLAYER_W // 2
                if ammo >= shots_cost:
                    ammo -= shots_cost
                    if weapon_level == 1:
                        bullets.append(pygame.Rect(center_x - 2, player_y, 4, 15))
                    elif weapon_level == 2:
                        bullets.append(pygame.Rect(center_x - 14, player_y + 6, 4, 15))
                        bullets.append(pygame.Rect(center_x + 10, player_y + 6, 4, 15))
                    elif weapon_level >= 3:
                        bullets.append(pygame.Rect(center_x - 2, player_y, 4, 15))
                        bullets.append(pygame.Rect(center_x - 22, player_y + 12, 4, 15))
                        bullets.append(pygame.Rect(center_x + 18, player_y + 12, 4, 15))

    if not game_over and not in_shop:
        score_tick_timer += 1
        if score_tick_timer >= 30:
            score_tick_timer = 0
            score += 1
            sync_high_score()

        keys = pygame.key.get_pressed()
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and player_x > 10:
            player_x -= player_speed
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player_x < SCREEN_WIDTH - PLAYER_W - 10:
            player_x += player_speed
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and player_y > 10:
            player_y -= player_speed
        if (keys[pygame.K_DOWN] or keys[pygame.K_s]) and player_y < SCREEN_HEIGHT - PLAYER_H - 10:
            player_y += player_speed

        milestone = (score // 500) * 500
        if milestone >= 500 and milestone > last_boss_score and not boss_active:
            start_boss_fight(milestone)

        if boss_active:
            meteors.clear()

            boss_x += boss_direction
            if boss_x <= 50 or boss_x >= SCREEN_WIDTH - BOSS_W - 50:
                boss_direction *= -1

            boss_shoot_timer += 1
            shoot_interval = max(48, 80 - (score // 500) * 6)
            if boss_shoot_timer >= shoot_interval:
                boss_shoot_timer = 0
                missile_speed = min(6.5, 4.3 + (score // 500) * 0.25)
                for mx in [boss_x + 26, boss_x + BOSS_W - 26]:
                    my = boss_y + BOSS_H - 12
                    target_x = player_x + PLAYER_W // 2
                    target_y = player_y + PLAYER_H // 2
                    dx = target_x - mx
                    dy = target_y - my
                    dist = math.hypot(dx, dy) or 1.0
                    boss_bullets.append({
                        "x": float(mx),
                        "y": float(my),
                        "vx": (dx / dist) * missile_speed,
                        "vy": (dy / dist) * missile_speed,
                        "speed": missile_speed,
                        "turn_rate": 0.03,
                        "aim_frames": 25,
                    })
        else:
            difficulty_multiplier = 1 + (score // 100) * 0.15

            spawn_timer += 1
            if spawn_timer > max(12, 30 - int(score // 40)):
                meteor_x = random.randint(0, max(0, SCREEN_WIDTH - ENEMY_SIZE))
                meteor_speed = int(random.randint(4, 8) * difficulty_multiplier)
                meteors.append({
                    "rect": pygame.Rect(meteor_x, -ENEMY_SIZE, ENEMY_SIZE, ENEMY_SIZE),
                    "speed": meteor_speed
                })

                if random.random() > 0.93:
                    coin_x = random.randint(0, max(0, SCREEN_WIDTH - COIN_SIZE))
                    coins.append({"rect": pygame.Rect(coin_x, -COIN_SIZE, COIN_SIZE, COIN_SIZE), "speed": 4})

                if random.random() > 0.97:
                    ammo_x = random.randint(0, max(0, SCREEN_WIDTH - AMMO_W))
                    ammo_boxes.append({"rect": pygame.Rect(ammo_x, -AMMO_H, AMMO_W, AMMO_H), "speed": 3})

                spawn_timer = 0

        player_rect = pygame.Rect(player_x + 24, player_y + 14, PLAYER_W - 48, PLAYER_H - 26)
        boss_rect = pygame.Rect(boss_x + 10, boss_y + 10, BOSS_W - 20, BOSS_H - 20)

        for bullet in bullets[:]:
            bullet.y -= 12
            if bullet.y < 0:
                bullets.remove(bullet)
            else:
                bullet_removed = False

                if boss_active and bullet.colliderect(boss_rect):
                    bullets.remove(bullet)
                    bullet_removed = True
                    boss_hp -= 10
                    if boss_hp <= 0:
                        boss_active = False
                        boss_bullets.clear()
                        score += 200
                        money += 150
                        sync_high_score()

                if not boss_active:
                    for meteor in meteors[:]:
                        if bullet.colliderect(meteor["rect"]):
                            bullets.remove(bullet)
                            bullet_removed = True
                            meteors.remove(meteor)
                            score += 10
                            money += 10
                            sync_high_score()
                            break
                if bullet_removed:
                    continue

        for meteor in meteors[:]:
            meteor["rect"].y += meteor["speed"]
            if player_rect.colliderect(meteor["rect"]):
                if shield_active:
                    shield_active = False
                    meteors.remove(meteor)
                else:
                    game_over = True
                    sync_high_score()
            elif meteor["rect"].y > SCREEN_HEIGHT:
                meteors.remove(meteor)
                score += 5
                sync_high_score()

        for coin in coins[:]:
            coin["rect"].y += coin["speed"]
            if player_rect.colliderect(coin["rect"]):
                coins.remove(coin)
                money += 20
            elif coin["rect"].y > SCREEN_HEIGHT:
                coins.remove(coin)

        for box in ammo_boxes[:]:
            box["rect"].y += box["speed"]
            if player_rect.colliderect(box["rect"]):
                ammo_boxes.remove(box)
                ammo += 15
            elif box["rect"].y > SCREEN_HEIGHT:
                ammo_boxes.remove(box)

        for missile in boss_bullets[:]:
            if missile["aim_frames"] > 0:
                missile["aim_frames"] -= 1
                target_x = player_x + PLAYER_W // 2
                target_y = player_y + PLAYER_H // 2
                desired_angle = math.atan2(target_y - missile["y"], target_x - missile["x"])
                current_angle = math.atan2(missile["vy"], missile["vx"])
                diff = (desired_angle - current_angle + math.pi) % (2 * math.pi) - math.pi
                turn = max(-missile["turn_rate"], min(missile["turn_rate"], diff))
                new_angle = current_angle + turn
                speed = missile["speed"]
                missile["vx"] = math.cos(new_angle) * speed
                missile["vy"] = math.sin(new_angle) * speed

            missile["x"] += missile["vx"]
            missile["y"] += missile["vy"]

            m_rect = pygame.Rect(int(missile["x"]) - 6, int(missile["y"]) - 6, 12, 12)
            if player_rect.colliderect(m_rect):
                if shield_active:
                    shield_active = False
                    boss_bullets.remove(missile)
                else:
                    game_over = True
                    sync_high_score()
            elif (
                missile["y"] > SCREEN_HEIGHT + 20
                or missile["y"] < -20
                or missile["x"] < -20
                or missile["x"] > SCREEN_WIDTH + 20
            ):
                boss_bullets.remove(missile)

    if player_image is not None:
        screen.blit(player_image, (player_x, player_y))
    else:
        draw_fallback_ship(screen, player_x, player_y, PLAYER_W, PLAYER_H)

    if shield_active:
        pygame.draw.circle(
            screen,
            (100, 200, 255),
            (player_x + PLAYER_W // 2, player_y + PLAYER_H // 2),
            max(PLAYER_W, PLAYER_H) // 2 + 6,
            2
        )

    for bullet in bullets:
        pygame.draw.rect(screen, BULLET_COLOR, bullet)

    for meteor in meteors:
        if enemy_image is not None:
            screen.blit(enemy_image, meteor["rect"].topleft)
        else:
            pygame.draw.rect(screen, METEOR_COLOR, meteor["rect"], border_radius=6)

    for coin in coins:
        if coin_image is not None:
            screen.blit(coin_image, coin["rect"].topleft)
        else:
            pygame.draw.ellipse(screen, COIN_COLOR, coin["rect"])

    for box in ammo_boxes:
        if ammo_image is not None:
            screen.blit(ammo_image, box["rect"].topleft)
        else:
            pygame.draw.rect(screen, AMMO_COLOR, box["rect"], border_radius=4)

    if boss_active:
        if boss_image is not None:
            screen.blit(boss_image, (boss_x, boss_y))
        else:
            pygame.draw.rect(screen, BOSS_COLOR, (boss_x, boss_y, BOSS_W, BOSS_H), border_radius=8)

        hp_bar_width = BOSS_W
        current_hp_width = max(0, int(hp_bar_width * (boss_hp / boss_max_hp)))
        pygame.draw.rect(screen, (50, 50, 50), (boss_x, boss_y - 16, hp_bar_width, 8))
        pygame.draw.rect(screen, (255, 50, 50), (boss_x, boss_y - 16, current_hp_width, 8))

        boss_label = small_font.render(f"БОСС {boss_tier} | HP: {boss_hp}", True, WHITE)
        screen.blit(boss_label, (boss_x + BOSS_W // 2 - boss_label.get_width() // 2, boss_y - 35))

        for missile in boss_bullets:
            draw_homing_missile(screen, missile)

    score_text = hud_font.render(
        f"Очки: {score} | Рекорд: {high_score} | Деньги: ${money} | Патроны: {ammo}",
        True,
        WHITE,
    )
    screen.blit(score_text, (20, 20))

    hint_text = hud_font.render("Нажми [Q] — Магазин | [Пробел] — Стрелять | [F11] — Полный экран", True, (180, 180, 200))
    screen.blit(hint_text, (20, 50))

    for idx, line in enumerate(STATUS_LINES):
        color = (130, 255, 130) if line.endswith("OK") else (255, 110, 110)
        st_surf = small_font.render(line, True, color)
        screen.blit(st_surf, (20, SCREEN_HEIGHT - 125 + idx * 18))

    if in_shop:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        shop_w, shop_h = 420, 400
        shop_x = SCREEN_WIDTH // 2 - shop_w // 2
        shop_y = SCREEN_HEIGHT // 2 - shop_h // 2
        shop_box = pygame.Rect(shop_x, shop_y, shop_w, shop_h)
        pygame.draw.rect(screen, SHOP_BG, shop_box, border_radius=10)
        pygame.draw.rect(screen, WHITE, shop_box, 2, border_radius=10)

        title = hud_font.render("МАГАЗИН УЛУЧШЕНИЙ", True, WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, shop_y + 30))

        w_status = f"Уровень: {weapon_level}/3 (Макс)" if weapon_level >= 3 else "[1] Улучшить пушку — $50"
        s_status = f"Уровень: {speed_level}/3 (Макс)" if speed_level >= 3 else "[2] Скорость корабля — $30"
        sh_status = "Щит куплен!" if shield_active else "[3] Энергощит — $100"

        screen.blit(hud_font.render(w_status, True, WHITE), (shop_x + 30, shop_y + 100))
        screen.blit(hud_font.render(s_status, True, WHITE), (shop_x + 30, shop_y + 160))
        screen.blit(hud_font.render(sh_status, True, WHITE), (shop_x + 30, shop_y + 220))

        close_hint = hud_font.render("Нажмите [Q] для возврата", True, (150, 150, 170))
        screen.blit(close_hint, (SCREEN_WIDTH // 2 - close_hint.get_width() // 2, shop_y + 330))

    if game_over:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        over_text = large_font.render("ИГРА ОКОНЧЕНА", True, (255, 90, 90))
        stats_text = hud_font.render(f"Очки: {score}   |   Рекорд: {high_score}", True, WHITE)
        restart_text = hud_font.render("Нажмите ПРОБЕЛ для перезапуска", True, WHITE)

        screen.blit(over_text, (SCREEN_WIDTH // 2 - over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 75))
        screen.blit(stats_text, (SCREEN_WIDTH // 2 - stats_text.get_width() // 2, SCREEN_HEIGHT // 2 - 15))

        if new_record_achieved:
            rec_text = hud_font.render("НОВЫЙ РЕКОРД!", True, GOLD)
            screen.blit(rec_text, (SCREEN_WIDTH // 2 - rec_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 60))
        else:
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 30))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
