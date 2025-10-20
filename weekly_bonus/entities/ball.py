"""Definit la balle rebondissante."""

import random
from typing import Tuple

import pygame

from weekly_bonus import settings


class Ball:
    """Balle avec un rebond simple sur les axes."""

    def __init__(self, start_pos: Tuple[int, int]) -> None:
        self.radius = settings.BALL_RADIUS
        self.rect = pygame.Rect(
            start_pos[0] - self.radius,
            start_pos[1] - self.radius,
            self.radius * 2,
            self.radius * 2,
        )
        # Ajout d'un leger angle horizontal aleatoire pour varier les parties.
        horizontal = random.choice((-1, 1)) * 0.7
        self.velocity = pygame.Vector2(horizontal, -1).normalize() * \
            settings.BALL_SPEED

    def update(self, dt: float) -> None:
        """Deplace la balle et gere les rebonds sur les bords de la fenetre."""
        movement = self.velocity * dt
        self.rect.x += int(movement.x)
        self.rect.y += int(movement.y)

        if self.rect.left <= 0 or self.rect.right >= settings.SCREEN_WIDTH:
            self.velocity.x *= -1

        if self.rect.top <= 0:
            self.velocity.y *= -1

    def draw(self, surface: pygame.Surface) -> None:
        """Dessine la balle avec un halo lumineux."""
        pygame.draw.circle(
            surface,
            settings.COLOR_BALL_GLOW,
            self.rect.center,
            self.radius + 4,
        )
        pygame.draw.circle(
            surface,
            settings.COLOR_BALL,
            self.rect.center,
            self.radius,
        )

    def bounce_vertically(self) -> None:
        """Inverse la direction verticale tout en gardant la vitesse."""
        self.velocity.y *= -1

    def bounce_horizontally(self) -> None:
        """Inverse la direction horizontale tout en gardant la vitesse."""
        self.velocity.x *= -1
