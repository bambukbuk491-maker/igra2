#Настройки экрана, цветов, размеров и путей.
from pathlib import Path
import pygame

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

# Имена файлов в папке проекта
BASE_DIR = Path(__file__).resolve().parent
BG_FILENAME = "photo_2026-12-07_13-59-21.jpg"
PLAYER_FILENAME = "photo_2026-12-07_13-59-12.jpg"
ENEMY_FILENAME = "photo_2026-12-07_13-59-17.jpg"
COIN_FILENAME = "photo_2026-12-07_13-59-19.jpg"
AMMO_FILENAME = "photo_2026-12-07_13-59-15.jpg"
BOSS_FILENAME = "images.jpg"
HIGHSCORE_PATH = BASE_DIR / "highscore.json"
