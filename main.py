"""Point d'entrée du jeu Memory."""
from controller.game_controller import GameController
from model.game import Game
from view.game_view import GameView


def main() -> None:
    view = GameView()                        # 1. la fenêtre Tkinter
    game = Game(scheduler=view.schedule)     # 2. le modèle ; les délais passent par root.after
    controller = GameController(game, view)  # 3. le contrôleur relie les deux
    controller.start()                       # 4. nouvelle partie + chrono + boucle Tkinter


if __name__ == "__main__":
    main()
