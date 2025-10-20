"""Effets visuels legers pour le jeu."""

import pygame

from weekly_bonus import settings


class Explosion:
    """Animation circulaire simple pour signaler une brique explosive."""

    def __init__(
        self,
        position: tuple[int, int],
        radius: int,
        duration: float,
    ) -> None:
        self.position = pygame.Vector2(position)
        self.base_radius = radius
        self.duration = duration
        self.elapsed = 0.0
        self.active = True

    def update(self, dt: float) -> None:
        """Fait avancer l'animation et la desactive lorsqu'elle se termine."""
        if not self.active:
            return
        self.elapsed += dt
        if self.elapsed >= self.duration:
            self.active = False

    def draw(self, surface: pygame.Surface) -> None:
        """Dessine l'explosion avec un halo transparent."""
        if not self.active:
            return

        progress = self.elapsed / self.duration if self.duration > 0 else 1.0
        radius = int(self.base_radius * (0.5 + progress))
        alpha = max(0, int(255 * (1 - progress)))

        circle_surface = pygame.Surface(
            (radius * 2, radius * 2), pygame.SRCALPHA
        )
        pygame.draw.circle(
            circle_surface,
            (*settings.COLOR_EXPLOSION, alpha),
            (radius, radius),
            radius,
        )
        pygame.draw.circle(
            circle_surface,
            (*settings.COLOR_EXPLOSION, min(255, alpha + 60)),
            (radius, radius),
            radius // 2,
        )

        surface.blit(
            circle_surface,
            (self.position.x - radius, self.position.y - radius),
        )
