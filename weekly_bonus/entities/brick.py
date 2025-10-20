"""Definition d'une brique utilisee pour construire un niveau."""

import pygame

from weekly_bonus import settings


class Brick:
    """Rectangle simple qui disparait apres un impact avec la balle."""

    def __init__(
        self,
        rect: pygame.Rect,
        color: tuple[int, int, int],
        kind: str = "normal",
    ) -> None:
        self.rect = rect
        self.color = color
        self.alive = True
        self.kind = kind

    def draw(self, surface: pygame.Surface) -> None:
        """Dessine la brique tant qu'elle est intacte."""
        if not self.alive:
            return
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, settings.COLOR_BACKGROUND, self.rect, 2)

        if self.kind == "explosive":
            pygame.draw.rect(surface, settings.COLOR_EXPLOSION, self.rect, 2)
            pygame.draw.line(
                surface,
                settings.COLOR_EXPLOSION,
                self.rect.topleft,
                self.rect.bottomright,
                width=2,
            )
            pygame.draw.line(
                surface,
                settings.COLOR_EXPLOSION,
                self.rect.topright,
                self.rect.bottomleft,
                width=2,
            )
