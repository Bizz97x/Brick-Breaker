"""Definit les raquettes controlees par les joueuses."""

import pygame

from weekly_bonus import settings


class Paddle:
    """Raquette controlable qui se deplace horizontalement."""

    def __init__(self, screen_width: int, y_position: int) -> None:
        self.width = settings.PADDLE_WIDTH
        self.height = settings.PADDLE_HEIGHT
        self.speed = settings.PADDLE_SPEED
        x_center = screen_width // 2 - self.width // 2
        self.rect = pygame.Rect(x_center, y_position, self.width, self.height)

    def update(self, dt: float, direction: int) -> None:
        """Deplace la raquette et la garde dans l'ecran."""
        dx = direction * self.speed * dt
        self.rect.x += int(dx)
        # Contenir la raquette dans la fenetre.
        self.rect.x = max(
            0,
            min(self.rect.x, settings.SCREEN_WIDTH - self.width),
        )

    def draw(self, surface: pygame.Surface) -> None:
        """Dessine la raquette avec un leger effet lumineux."""
        pygame.draw.rect(
            surface,
            settings.COLOR_PADDLE,
            self.rect,
            border_radius=10,
        )

        highlight_rect = pygame.Rect(
            self.rect.x,
            self.rect.y,
            self.rect.width,
            self.rect.height // 2,
        )
        highlight_surface = pygame.Surface(highlight_rect.size, pygame.SRCALPHA)
        highlight_surface.fill(
            (*settings.COLOR_PADDLE_HIGHLIGHT, 120),
        )
        surface.blit(highlight_surface, highlight_rect.topleft)

        pygame.draw.rect(
            surface,
            settings.COLOR_BALL,
            self.rect,
            width=2,
            border_radius=10,
        )
