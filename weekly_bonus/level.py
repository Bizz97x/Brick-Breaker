"""Outils pour construire les niveaux depuis la configuration."""

import random
import pygame

from weekly_bonus import settings
from weekly_bonus.entities.brick import Brick


def create_basic_layout() -> list[Brick]:
    """Genere une grille de briques en haut de l'ecran.

    En conservant cette logique dans un module dedie il est facile de changer
    la disposition pour de futurs niveaux ou briques speciales.
    """
    bricks: list[Brick] = []
    total_width = (
        settings.BRICK_COLUMNS * settings.BRICK_WIDTH
        + (settings.BRICK_COLUMNS - 1) * settings.BRICK_HORIZONTAL_PADDING
    )
    start_x = (settings.SCREEN_WIDTH - total_width) // 2

    for row in range(settings.BRICK_ROWS):
        row_color = settings.COLOR_BRICK_ROWS[row % len(
            settings.COLOR_BRICK_ROWS)]
        for col in range(settings.BRICK_COLUMNS):
            x = start_x + col * (settings.BRICK_WIDTH +
                                 settings.BRICK_HORIZONTAL_PADDING)
            y = (
                settings.BRICK_TOP_OFFSET
                + row * (settings.BRICK_HEIGHT +
                         settings.BRICK_VERTICAL_PADDING)
            )
            rect = pygame.Rect(x, y, settings.BRICK_WIDTH,
                               settings.BRICK_HEIGHT)
            kind = (
                "explosive"
                if random.random() < settings.EXPLOSIVE_BRICK_CHANCE
                else "normal"
            )
            bricks.append(Brick(rect, row_color, kind=kind))

    return bricks
