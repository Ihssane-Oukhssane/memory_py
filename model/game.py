"""Logique du jeu. Aucune dépendance à l'interface graphique :
la vue s'abonne comme observateur (GameListener)."""
import random
import time
from enum import Enum, auto
from typing import Callable, List, Optional

from model.board import Board
from model.card import Card
from model.difficulty import Difficulty
from model.game_timer import GameTimer
from model.score import Score
from model.score_manager import ScoreManager

# Symboles du jeu (codes Unicode BMP, compatibles avec Tkinter) :
# coeur, etoile, carreau, trefle, pique, soleil, parapluie, telephone, avion,
# fleur, trefle a 3 feuilles, musique, eclair, ancre, ciseaux, cafe, ballon, lune
SYMBOLS = ["\u2665", "\u2605", "\u2666", "\u2663", "\u2660", "\u2600",
           "\u2602", "\u260e", "\u2708", "\u273f", "\u2618", "\u266b",
           "\u26a1", "\u2693", "\u2702", "\u2615", "\u26bd", "\u263e"]


class GameState(Enum):
    READY = auto()
    PLAYING = auto()
    CHECKING = auto()
    WON = auto()


class GameListener:
    """Interface Observer : les méthodes sont facultatives (vides par défaut)."""

    def onCardChanged(self, index: int, c: Card) -> None: ...
    def onMovesChanged(self, moves: int) -> None: ...
    def onTimeChanged(self, seconds: int) -> None: ...
    def onGameWon(self, s: Score, newRecord: bool) -> None: ...


class Game:
    RESOLVE_DELAY_MS = 800

    def __init__(self,
                 scoreManager: Optional[ScoreManager] = None,
                 scheduler: Optional[Callable[[int, Callable[[], None]], None]] = None,
                 rng: Optional[random.Random] = None,
                 clock: Callable[[], float] = time.monotonic):
        self._scoreManager = scoreManager or ScoreManager()
        # scheduler(delai_ms, fonction) : exécute la fonction plus tard, sans bloquer.
        # Par défaut : exécution immédiate (pratique pour les tests).
        self._schedule = scheduler or (lambda delay_ms, callback: callback())
        self._rng = rng or random.Random()
        self._timer = GameTimer(clock)
        self._listeners: List[GameListener] = []

        self._board: Optional[Board] = None
        self._difficulty = Difficulty.EASY_4x4
        self._state = GameState.READY
        self._moves = 0
        self._first: Optional[Card] = None
        self._second: Optional[Card] = None
        self._token = 0          # invalide une résolution planifiée si on recommence

    # ----- Observer -----
    def addListener(self, listener: GameListener) -> None:
        self._listeners.append(listener)

    def removeListener(self, listener: GameListener) -> None:
        self._listeners.remove(listener)

    def _notify(self, method: str, *args) -> None:
        for listener in list(self._listeners):
            getattr(listener, method)(*args)

    # ----- Accès en lecture -----
    @property
    def board(self) -> Optional[Board]:
        return self._board

    @property
    def state(self) -> GameState:
        return self._state

    @property
    def difficulty(self) -> Difficulty:
        return self._difficulty

    def getMoves(self) -> int:
        return self._moves

    def isWon(self) -> bool:
        return self._state == GameState.WON

    def getBestScore(self) -> Optional[Score]:
        return self._scoreManager.load(self._difficulty)

    # ----- Logique -----
    def newGame(self, d: Difficulty) -> None:
        self._token += 1
        self._timer.reset()
        self._difficulty = d
        symbols = self._rng.sample(SYMBOLS, d.pairCount())
        self._board = Board(d, symbols, self._rng)
        self._moves = 0
        self._first = self._second = None
        self._state = GameState.READY
        self._notify("onMovesChanged", 0)
        self._notify("onTimeChanged", 0)

    def tick(self) -> None:
        """Appelée régulièrement par le contrôleur pour rafraîchir le temps."""
        self._notify("onTimeChanged", self._timer.getElapsedSeconds())

    def selectCard(self, index: int) -> None:
        if self._board is None or self._state in (GameState.CHECKING, GameState.WON):
            return
        if not 0 <= index < self._board.size ** 2:
            return
        card = self._board.getCard(index)
        if not card.isHidden():
            return

        if self._state == GameState.READY:
            self._timer.start()
            self._state = GameState.PLAYING

        card.reveal()
        self._notify("onCardChanged", index, card)

        if self._first is None:
            self._first = card
            return

        self._second = card
        self._moves += 1
        self._notify("onMovesChanged", self._moves)
        self._state = GameState.CHECKING

        if self._first.matches(card):
            self.resolvePair()
        else:
            token = self._token
            self._schedule(self.RESOLVE_DELAY_MS,
                           lambda: self.resolvePair() if token == self._token else None)

    def resolvePair(self) -> None:
        board = self._board
        first, second = self._first, self._second
        if board is None or first is None or second is None:
            return

        if first.matches(second):
            first.match()
            second.match()
        else:
            first.hide()
            second.hide()

        cards = board.getCards()
        i1, i2 = cards.index(first), cards.index(second)
        self._first = self._second = None
        self._notify("onCardChanged", i1, first)
        self._notify("onCardChanged", i2, second)

        if board.allMatched():
            self._timer.stop()
            self._state = GameState.WON
            score = Score(self._moves, self._timer.getElapsedSeconds())
            record = self._scoreManager.updateIfBest(self._difficulty, score)
            self._notify("onGameWon", score, record)
        else:
            self._state = GameState.PLAYING
