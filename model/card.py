"""Une carte du jeu : un symbole et un état."""
from enum import Enum, auto


class CardState(Enum):
    HIDDEN = auto()
    REVEALED = auto()
    MATCHED = auto()


class Card:
    def __init__(self, card_id: int, symbol: str):
        self._id = card_id
        self._symbol = symbol
        self._state = CardState.HIDDEN

    @property
    def id(self) -> int:
        return self._id

    @property
    def symbol(self) -> str:
        return self._symbol

    @property
    def state(self) -> CardState:
        return self._state

    def reveal(self) -> None:
        if self._state == CardState.HIDDEN:
            self._state = CardState.REVEALED

    def hide(self) -> None:
        if self._state == CardState.REVEALED:
            self._state = CardState.HIDDEN

    def match(self) -> None:
        self._state = CardState.MATCHED

    def isHidden(self) -> bool:
        return self._state == CardState.HIDDEN

    def isMatched(self) -> bool:
        return self._state == CardState.MATCHED

    def matches(self, other: "Card") -> bool:
        """Deux cartes forment une paire : même symbole, cartes différentes."""
        return self is not other and self._symbol == other._symbol
