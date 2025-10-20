"""Point d'entree du projet Brick Breaker weekly bonus."""

from weekly_bonus import BrickBreakerGame


def main() -> None:
    """Initialise pygame et demarre la boucle de jeu Brick Breaker."""
    game = BrickBreakerGame()
    game.run()


if __name__ == "__main__":
    main()
