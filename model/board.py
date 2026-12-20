"""Le plateau : création des paires et mélange des cartes."""
import random
from typing import List, Optional, Sequence

from model.card import Card
from model.difficulty import Difficulty


class Board:
    def __init__(self, d: Difficulty, symbols: Sequence[str],
                 rng: Optional[random.Random] = None):
        self._size = d.size()                 # côté de la grille
        self._rng = rng or random.Random()
        self._cards: List[Card] = []
        for i in range(d.pairCount()):
            symbol = symbols[i] if i < len(symbols) else str(i + 1)
            self._cards.append(Card(2 * i, symbol))
            self._cards.append(Card(2 * i + 1, symbol))
        self.shuffle()

    @property
    def size(self) -> int:
        return self._size

    def shuffle(self) -> None:
        """Mélange de Fisher-Yates (permutation uniforme)."""
        for i in range(len(self._cards) - 1, 0, -1):
            j = self._rng.randint(0, i)
            self._cards[i], self._cards[j] = self._cards[j], self._cards[i]

    def getCard(self, index: int) -> Card:
        return self._cards[index]

    def allMatched(self) -> bool:
        return all(card.isMatched() for card in self._cards)

    def getCards(self) -> List[Card]:
        return list(self._cards)
