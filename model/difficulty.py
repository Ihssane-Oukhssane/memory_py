"""Niveaux de difficulté : la valeur est le côté de la grille."""
from enum import Enum


class Difficulty(Enum):
    EASY_4x4 = 4   # grille 4 x 4 -> 8 paires
    HARD_6x6 = 6   # grille 6 x 6 -> 18 paires

    def size(self) -> int:
        return self.value

    def pairCount(self) -> int:
        return self.value * self.value // 2
