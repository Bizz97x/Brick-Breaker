"""Boucle de jeu principale et gestion de la scene Brick Breaker."""

from __future__ import annotations

import sys
from typing import Iterable

import pygame

from weekly_bonus import settings
from weekly_bonus.effects import Explosion
from weekly_bonus.entities.ball import Ball
from weekly_bonus.entities.brick import Brick
from weekly_bonus.entities.paddle import Paddle
from weekly_bonus.level import create_basic_layout


class BrickBreakerGame:
    """Encapsule la boucle pygame et l'etat global du jeu."""

    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        )
        pygame.display.set_caption("Weekly Bonus Brick Breaker")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.title_font = pygame.font.Font(None, 56)

        self.running = True
        self.game_active = False
        self.level_cleared = False
        self.scene = "menu"
        self.coop_mode = True

        self.paddles: list[Paddle] = []
        self.ball: Ball | None = None
        self.bricks: list[Brick] = []
        self.explosions: list[Explosion] = []
        self.score = 0
        self.story_lines: list[str] = []
        self.story_index = 0
        self.story_char_index = 0
        self.story_timer = 0.0
        self.story_speed = 40.0

        self.reset()
        self.game_active = False

    def reset(self) -> None:
        """Reinitialise le niveau selon le mode actif."""
        paddle_positions = (
            settings.PADDLE_Y_POSITIONS
            if self.coop_mode
            else (settings.SINGLE_PADDLE_Y_POSITION,)
        )
        self.paddles = [
            Paddle(settings.SCREEN_WIDTH, y) for y in paddle_positions
        ]
        ball_start = (
            settings.SCREEN_WIDTH // 2,
            min(paddle.rect.top for paddle in self.paddles)
            - settings.BALL_RADIUS
            - 4,
        )
        self.ball = Ball(ball_start)
        self.bricks = create_basic_layout()
        self.explosions = []
        self.game_active = True
        self.level_cleared = False
        self.score = 0

    def run(self) -> None:
        """Boucle principale qui gere evenements et rendu."""
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000.0
            self._handle_events()
            if self.scene == "game":
                self._update_game(dt)
            elif self.scene == "story":
                self._update_story(dt)
            self._draw()

        pygame.quit()
        sys.exit()

    def _handle_events(self) -> None:
        """Gere les evenements de fermeture, menu et redemarrage."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

                if self.scene == "menu":
                    if event.key in (pygame.K_1, pygame.K_KP1):
                        self.coop_mode = False
                        self._start_story()
                    elif event.key in (pygame.K_2, pygame.K_KP2):
                        self.coop_mode = True
                        self._start_game()
                elif self.scene == "story":
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self._advance_story()
                    elif event.key == pygame.K_m:
                        self.scene = "menu"
                        self.game_active = False
                else:
                    if event.key == pygame.K_SPACE and not self.game_active:
                        self.reset()
                    if event.key == pygame.K_m:
                        self.scene = "menu"
                        self.game_active = False

    def _start_game(self) -> None:
        """Passe du menu au jeu en relancant un niveau propre."""
        self.reset()
        self.scene = "game"

    def _start_story(self) -> None:
        """Prepare la sequence narrative avant le mode solo."""
        self.story_lines = [
            "Balle : Salut Raquette, veux-tu former une equipe avec moi ?",
            "Raquette : Evidemment, je protegerai ton elan contre ces blocs.",
            "Balle : Ensemble nous viserons chaque mur jusqu'a la victoire.",
            "Raquette : Je garderai le rythme, tu frapperas avec precision.",
            "Narrateur : Leur alliance est scellee, la bataille peut commencer !",
        ]
        self.story_index = 0
        self.story_char_index = 0
        self.story_timer = 0.0
        self.game_active = False
        self.scene = "story"

    def _advance_story(self) -> None:
        """Affiche la suite de la story ou demarre la partie."""
        if not self.story_lines:
            self._start_game()
            return

        if self.story_index >= len(self.story_lines):
            self._start_game()
            return

        current_line = self.story_lines[self.story_index]
        if self.story_char_index < len(current_line):
            self.story_char_index = len(current_line)
            return

        self.story_index += 1
        if self.story_index >= len(self.story_lines):
            self._start_game()
        else:
            self.story_timer = 0.0
            self.story_char_index = 0

    def _update_game(self, dt: float) -> None:
        """Actualise gameplay et effets visuels."""
        assert self.ball
        if self.game_active:
            assert self.paddles
            self._update_gameplay(dt)

        for explosion in self.explosions:
            explosion.update(dt)
        self.explosions = [exp for exp in self.explosions if exp.active]

    def _update_story(self, dt: float) -> None:
        """Provoque l'affichage progressif du texte de story."""
        if not self.story_lines or self.story_index >= len(self.story_lines):
            return
        self.story_timer += dt * self.story_speed
        current_line = self.story_lines[self.story_index]
        self.story_char_index = min(
            len(current_line), int(self.story_timer)
        )

    def _update_gameplay(self, dt: float) -> None:
        """Met a jour mouvements et collisions pour la manche courante."""
        assert self.paddles and self.ball
        directions = self._compute_directions()
        for paddle, direction in zip(self.paddles, directions):
            paddle.update(dt, direction)
        self.ball.update(dt)

        self._handle_paddle_collision()
        self._handle_brick_collisions()
        self._check_fail_condition()
        self._check_victory_condition()

    def _compute_directions(self) -> list[int]:
        """Retourne la direction de chaque raquette (-1, 0, 1)."""
        keys = pygame.key.get_pressed()
        directions: list[int] = []

        direction_player_one = 0
        if keys[pygame.K_LEFT]:
            direction_player_one -= 1
        if keys[pygame.K_RIGHT]:
            direction_player_one += 1
        directions.append(direction_player_one)

        if self.coop_mode:
            direction_player_two = 0
            if keys[pygame.K_q]:
                direction_player_two -= 1
            if keys[pygame.K_d]:
                direction_player_two += 1
            directions.append(direction_player_two)

        return directions

    def _handle_paddle_collision(self) -> None:
        """Fait rebondir la balle lorsqu'elle touche une raquette."""
        assert self.paddles and self.ball
        for paddle in self.paddles:
            if not self.ball.rect.colliderect(paddle.rect):
                continue

            coming_from_above = (
                self.ball.velocity.y > 0
                and self.ball.rect.centery <= paddle.rect.centery
            )
            coming_from_below = (
                self.ball.velocity.y < 0
                and self.ball.rect.centery >= paddle.rect.centery
            )

            if not (coming_from_above or coming_from_below):
                continue

            offset = (self.ball.rect.centerx - paddle.rect.centerx) / (
                paddle.width / 2
            )
            offset = max(-1.0, min(1.0, offset))
            self.ball.velocity.x = offset * settings.BALL_SPEED
            self.ball.bounce_vertically()

            if coming_from_above:
                self.ball.rect.bottom = paddle.rect.top - 1
            else:
                self.ball.rect.top = paddle.rect.bottom + 1

    def _handle_brick_collisions(self) -> None:
        """Detruit les briques touchees et gere les effets associes."""
        assert self.ball
        for brick in self.bricks:
            if not brick.alive:
                continue
            if brick.rect.colliderect(self.ball.rect):
                brick.alive = False
                self._bounce_from_brick(brick)
                self.score += settings.POINTS_PER_BRICK

                if brick.kind == "explosive":
                    extra = self._trigger_explosion(brick)
                    self.score += settings.POINTS_PER_BRICK * extra

                break

    def _bounce_from_brick(self, brick: Brick) -> None:
        """Choisit l'axe de rebond selon le recouvrement minimal."""
        assert self.ball
        overlap_left = self.ball.rect.right - brick.rect.left
        overlap_right = brick.rect.right - self.ball.rect.left
        overlap_top = self.ball.rect.bottom - brick.rect.top
        overlap_bottom = brick.rect.bottom - self.ball.rect.top

        min_horizontal = min(overlap_left, overlap_right)
        min_vertical = min(overlap_top, overlap_bottom)

        if min_horizontal < min_vertical:
            self.ball.bounce_horizontally()
        else:
            self.ball.bounce_vertically()

    def _trigger_explosion(self, brick: Brick) -> int:
        """Cree une explosion et detruit les briques voisines.

        Retourne le nombre de briques supplementaires pour le score.
        """
        explosion = Explosion(
            brick.rect.center,
            settings.EXPLOSION_RADIUS,
            settings.EXPLOSION_DURATION,
        )
        self.explosions.append(explosion)

        destroyed = 0
        origin = pygame.Vector2(brick.rect.center)
        for other in self.bricks:
            if not other.alive or other is brick:
                continue
            if (
                pygame.Vector2(other.rect.center).distance_to(origin)
                <= settings.EXPLOSION_RADIUS
            ):
                other.alive = False
                destroyed += 1
        return destroyed

    def _check_fail_condition(self) -> None:
        """Met fin a la manche si la balle quitte l'ecran."""
        assert self.ball
        if self.ball.rect.top > settings.SCREEN_HEIGHT:
            self.game_active = False

    def _check_victory_condition(self) -> None:
        """Stoppe la manche quand toutes les briques sont detruites."""
        if all(not brick.alive for brick in self.bricks):
            self.game_active = False
            self.level_cleared = True

    def _draw(self) -> None:
        """Dessine soit le menu soit la scene de jeu."""
        if self.scene == "menu":
            self._draw_menu()
            pygame.display.flip()
            return
        if self.scene == "story":
            self._draw_story()
            pygame.display.flip()
            return

        assert self.paddles and self.ball
        self.screen.fill(settings.COLOR_BACKGROUND)

        for paddle in self.paddles:
            paddle.draw(self.screen)
        self.ball.draw(self.screen)
        self._draw_bricks(self.bricks)
        self._draw_explosions()
        self._draw_score()
        self._draw_hud()

        pygame.display.flip()

    def _draw_bricks(self, bricks: Iterable[Brick]) -> None:
        """Dessine chaque brique active."""
        for brick in bricks:
            brick.draw(self.screen)

    def _draw_explosions(self) -> None:
        """Affiche les halos des briques explosives."""
        for explosion in self.explosions:
            explosion.draw(self.screen)

    def _draw_hud(self) -> None:
        """Affiche le message de contexte en bas de l'ecran."""
        if not self.game_active:
            message = (
                "Niveau reussi ! ESPACE pour recommencer."
                if self.level_cleared
                else "La balle est perdue. ESPACE pour rejouer."
            )
        else:
            if self.coop_mode:
                message = (
                    "Mode coop : fleches = Joueur 1, Q/D = Joueur 2"
                )
            else:
                message = "Mode solo : fleches pour deplacer la raquette"

        text_surface = self.font.render(message, True, settings.COLOR_TEXT)
        text_rect = text_surface.get_rect(
            center=(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT - 20)
        )
        self.screen.blit(text_surface, text_rect)

    def _draw_story(self) -> None:
        """Affiche la story narrative avant le mode solo."""
        self.screen.fill(settings.COLOR_MENU_BACKGROUND)

        title_surface = self.title_font.render(
            "Story : Alliance", True, settings.COLOR_TEXT
        )
        title_rect = title_surface.get_rect(
            center=(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 4)
        )
        self.screen.blit(title_surface, title_rect)

        y_start = title_rect.bottom + 24
        spacing = 40

        for idx in range(min(self.story_index, len(self.story_lines))):
            line = self.story_lines[idx]
            line_surface = self.font.render(line, True, settings.COLOR_TEXT)
            line_rect = line_surface.get_rect(
                center=(settings.SCREEN_WIDTH // 2, y_start + idx * spacing)
            )
            self.screen.blit(line_surface, line_rect)

        if self.story_index < len(self.story_lines):
            current_line = self.story_lines[self.story_index]
            partial = current_line[: self.story_char_index]
            if partial:
                partial_surface = self.font.render(
                    partial, True, settings.COLOR_MENU_ACCENT
                )
                partial_rect = partial_surface.get_rect(
                    center=(
                        settings.SCREEN_WIDTH // 2,
                        y_start + self.story_index * spacing,
                    )
                )
                self.screen.blit(partial_surface, partial_rect)

        hint_surface = self.font.render(
            "Espace/Entree pour continuer, M pour retourner au menu",
            True,
            settings.COLOR_TEXT,
        )
        hint_rect = hint_surface.get_rect(
            center=(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT - 60)
        )
        self.screen.blit(hint_surface, hint_rect)

    def _draw_score(self) -> None:
        """Affiche le score commun en haut a gauche."""
        score_surface = self.font.render(
            f"Score : {self.score}", True, settings.COLOR_TEXT
        )
        score_background = pygame.Rect(10, 10, score_surface.get_width() + 16, 34)
        pygame.draw.rect(
            self.screen,
            settings.COLOR_MENU_BACKGROUND,
            score_background,
            border_radius=8,
        )
        pygame.draw.rect(
            self.screen,
            settings.COLOR_MENU_ACCENT,
            score_background,
            width=2,
            border_radius=8,
        )
        self.screen.blit(score_surface, (score_background.x + 8, score_background.y + 6))

    def _draw_menu(self) -> None:
        """Affiche le menu de selection du mode."""
        self.screen.fill(settings.COLOR_MENU_BACKGROUND)

        title_surface = self.title_font.render(
            "Brick Breaker", True, settings.COLOR_TEXT
        )
        title_rect = title_surface.get_rect(
            center=(settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 3)
        )
        self.screen.blit(title_surface, title_rect)

        subtitle_surface = self.font.render(
            "Weekly Bonus Edition", True, settings.COLOR_MENU_ACCENT
        )
        subtitle_rect = subtitle_surface.get_rect(
            center=(
                settings.SCREEN_WIDTH // 2,
                title_rect.bottom + 24,
            )
        )
        self.screen.blit(subtitle_surface, subtitle_rect)

        option_solo = self.font.render(
            "1 - Mode solo (une raquette)",
            True,
            settings.COLOR_TEXT,
        )
        solo_rect = option_solo.get_rect(
            center=(
                settings.SCREEN_WIDTH // 2,
                subtitle_rect.bottom + 60,
            )
        )
        self.screen.blit(option_solo, solo_rect)

        option_coop = self.font.render(
            "2 - Mode coop (deux raquettes)",
            True,
            settings.COLOR_TEXT,
        )
        coop_rect = option_coop.get_rect(
            center=(
                settings.SCREEN_WIDTH // 2,
                solo_rect.bottom + 40,
            )
        )
        self.screen.blit(option_coop, coop_rect)

        hint_surface = self.font.render(
            "Touche M pendant la partie pour revenir au menu",
            True,
            settings.COLOR_MENU_ACCENT,
        )
        hint_rect = hint_surface.get_rect(
            center=(
                settings.SCREEN_WIDTH // 2,
                coop_rect.bottom + 60,
            )
        )
        self.screen.blit(hint_surface, hint_rect)
