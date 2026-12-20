"""Contrôleur : relie la vue (clics) au modèle (logique du jeu)."""
from model.difficulty import Difficulty
from model.game import Game
from view.game_view import GameView


class GameController:
    TICK_MS = 250

    def __init__(self, game: Game, view: GameView):
        self._game = game
        self._view = view
        view.onCardClicked = self.onCardClicked
        view.onNewGame = self.onNewGame
        game.addListener(view)          # la vue observe le jeu

    def onCardClicked(self, index: int) -> None:
        self._game.selectCard(index)

    def onNewGame(self, d: Difficulty) -> None:
        self._game.newGame(d)
        self._view.render(self._game.board)
        self._view.showBest(self._game.getBestScore())

    def _tick(self) -> None:
        self._game.tick()
        self._view.schedule(self.TICK_MS, self._tick)

    def start(self) -> None:
        self.onNewGame(Difficulty.EASY_4x4)
        self._tick()
        self._view.run()
