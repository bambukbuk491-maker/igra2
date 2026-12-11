#Главный игровой цикл и механики.
import math
import random
import sys
import pygame

import config
from config import (
    clock,
    BG_COLOR,
    BULLET_COLOR,
    METEOR_COLOR,
    COIN_COLOR,
    AMMO_COLOR,
    BOSS_COLOR,
    PLAYER_W,
    PLAYER_H,
    ENEMY_SIZE,
    COIN_SIZE,
    AMMO_W,
    AMMO_H,
    BOSS_W,
    BOSS_H,
    create_display,
)
from storage import load_high_score, save_high_score
from assets import (
    raw_bg_image,
    player_image,
    enemy_image,
    coin_image,
    ammo_image,
    boss_image,
    status_lines,
    draw_fallback_ship,
)
from ui import (
    small_font as boss_label_font,
    draw_homing_missile,
    draw_hud,
    draw_shop,
    draw_game_over,
)

high_score = load_high_score()
new_record_achieved = False
bg_image = None


def update_background():
    global bg_image
    if raw_bg_image is not None:
        bg_image = pygame.transform.scale(raw_bg_image, (config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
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
    boss_x = config.SCREEN_WIDTH // 2 - BOSS_W // 2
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

    player_x = config.SCREEN_WIDTH // 2 - PLAYER_W // 2
    player_y = config.SCREEN_HEIGHT - PLAYER_H - 20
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
    boss_x = config.SCREEN_WIDTH // 2 - BOSS_W // 2
    boss_y = 75
    boss_direction = 3
    boss_shoot_timer = 0
    last_boss_score = 0


update_background()
reset_game()

running = True
while running:
    if bg_image is not None:
        config.screen.blit(bg_image, (0, 0))
    else:
        config.screen.fill(BG_COLOR)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_F11:
                old_w, old_h = config.SCREEN_WIDTH, config.SCREEN_HEIGHT
                config.fullscreen = not config.fullscreen
                config.screen = create_display(config.fullscreen)
                update_background()
                if old_w > 0 and old_h > 0:
                    scale_x = config.SCREEN_WIDTH / old_w
                    scale_y = config.SCREEN_HEIGHT / old_h
                    player_x = max(10, min(config.SCREEN_WIDTH - PLAYER_W - 10, int(player_x * scale_x)))
                    player_y = max(10, min(config.SCREEN_HEIGHT - PLAYER_H - 10, int(player_y * scale_y)))
                    boss_x = max(50, min(config.SCREEN_WIDTH - BOSS_W - 50, int(boss_x * scale_x)))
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
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player_x < config.SCREEN_WIDTH - PLAYER_W - 10:
            player_x += player_speed
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and player_y > 10:
            player_y -= player_speed
        if (keys[pygame.K_DOWN] or keys[pygame.K_s]) and player_y < config.SCREEN_HEIGHT - PLAYER_H - 10:
            player_y += player_speed

        milestone = (score // 500) * 500
        if milestone >= 500 and milestone > last_boss_score and not boss_active:
            start_boss_fight(milestone)

        if boss_active:
            meteors.clear()

            boss_x += boss_direction
            if boss_x <= 50 or boss_x >= config.SCREEN_WIDTH - BOSS_W - 50:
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
                meteor_x = random.randint(0, max(0, config.SCREEN_WIDTH - ENEMY_SIZE))
                meteor_speed = int(random.randint(4, 8) * difficulty_multiplier)
                meteors.append({
                    "rect": pygame.Rect(meteor_x, -ENEMY_SIZE, ENEMY_SIZE, ENEMY_SIZE),
                    "speed": meteor_speed
                })

                if random.random() > 0.93:
                    coin_x = random.randint(0, max(0, config.SCREEN_WIDTH - COIN_SIZE))
                    coins.append({"rect": pygame.Rect(coin_x, -COIN_SIZE, COIN_SIZE, COIN_SIZE), "speed": 4})

                if random.random() > 0.97:
                    ammo_x = random.randint(0, max(0, config.SCREEN_WIDTH - AMMO_W))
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
            elif meteor["rect"].y > config.SCREEN_HEIGHT:
                meteors.remove(meteor)
                score += 5
                sync_high_score()

        for coin in coins[:]:
            coin["rect"].y += coin["speed"]
            if player_rect.colliderect(coin["rect"]):
                coins.remove(coin)
                money += 20
            elif coin["rect"].y > config.SCREEN_HEIGHT:
                coins.remove(coin)

        for box in ammo_boxes[:]:
            box["rect"].y += box["speed"]
            if player_rect.colliderect(box["rect"]):
                ammo_boxes.remove(box)
                ammo += 15
            elif box["rect"].y > config.SCREEN_HEIGHT:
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
                missile["y"] > config.SCREEN_HEIGHT + 20
                or missile["y"] < -20
                or missile["x"] < -20
                or missile["x"] > config.SCREEN_WIDTH + 20
            ):
                boss_bullets.remove(missile)

    if player_image is not None:
        config.screen.blit(player_image, (player_x, player_y))
    else:
        draw_fallback_ship(config.screen, player_x, player_y, PLAYER_W, PLAYER_H)

    if shield_active:
        pygame.draw.circle(
            config.screen,
            (100, 200, 255),
            (player_x + PLAYER_W // 2, player_y + PLAYER_H // 2),
            max(PLAYER_W, PLAYER_H) // 2 + 6,
            2
        )

    for bullet in bullets:
        pygame.draw.rect(config.screen, BULLET_COLOR, bullet)

    for meteor in meteors:
        if enemy_image is not None:
            config.screen.blit(enemy_image, meteor["rect"].topleft)
        else:
            pygame.draw.rect(config.screen, METEOR_COLOR, meteor["rect"], border_radius=6)

    for coin in coins:
        if coin_image is not None:
            config.screen.blit(coin_image, coin["rect"].topleft)
        else:
            pygame.draw.ellipse(config.screen, COIN_COLOR, coin["rect"])

    for box in ammo_boxes:
        if ammo_image is not None:
            config.screen.blit(ammo_image, box["rect"].topleft)
        else:
            pygame.draw.rect(config.screen, AMMO_COLOR, box["rect"], border_radius=4)

    if boss_active:
        if boss_image is not None:
            config.screen.blit(boss_image, (boss_x, boss_y))
        else:
            pygame.draw.rect(config.screen, BOSS_COLOR, (boss_x, boss_y, BOSS_W, BOSS_H), border_radius=8)

        hp_bar_width = BOSS_W
        current_hp_width = max(0, int(hp_bar_width * (boss_hp / boss_max_hp)))
        pygame.draw.rect(config.screen, (50, 50, 50), (boss_x, boss_y - 16, hp_bar_width, 8))
        pygame.draw.rect(config.screen, (255, 50, 50), (boss_x, boss_y - 16, current_hp_width, 8))

        boss_label = boss_label_font.render(f"БОСС {boss_tier} | HP: {boss_hp}", True, (255, 255, 255))
        config.screen.blit(boss_label, (boss_x + BOSS_W // 2 - boss_label.get_width() // 2, boss_y - 35))

        for missile in boss_bullets:
            draw_homing_missile(config.screen, missile)

    draw_hud(config.screen, config.SCREEN_WIDTH, config.SCREEN_HEIGHT, score, high_score, money, ammo, status_lines)

    if in_shop:
        draw_shop(config.screen, config.SCREEN_WIDTH, config.SCREEN_HEIGHT, weapon_level, speed_level, shield_active)

    if game_over:
        draw_game_over(config.screen, config.SCREEN_WIDTH, config.SCREEN_HEIGHT, score, high_score, new_record_achieved)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
