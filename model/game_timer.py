"""Chronomètre du jeu (l'horloge est injectable pour les tests)."""
import time
from typing import Callable


class GameTimer:
    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._startTime = 0.0
        self._elapsed = 0.0
        self._running = False

    def start(self) -> None:
        self._startTime = self._clock()
        self._elapsed = 0.0
        self._running = True

    def stop(self) -> None:
        if self._running:
            self._elapsed = self._clock() - self._startTime
            self._running = False

    def reset(self) -> None:
        self._elapsed = 0.0
        self._running = False

    def getElapsedSeconds(self) -> int:
        if self._running:
            return int(self._clock() - self._startTime)
        return int(self._elapsed)
