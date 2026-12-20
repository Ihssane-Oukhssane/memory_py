"""Un résultat de partie : moins de coups d'abord, puis temps le plus court."""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Score:
    moves: int
    seconds: int

    def isBetterThan(self, other: Optional["Score"]) -> bool:
        if other is None:
            return True
        return (self.moves, self.seconds) < (other.moves, other.seconds)
