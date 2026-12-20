"""Sauvegarde du meilleur score par taille de grille (fichier JSON)."""
import json
from pathlib import Path
from typing import Optional, Union

from model.difficulty import Difficulty
from model.score import Score


class ScoreManager:
    def __init__(self, filePath: Union[str, Path, None] = None):
        if filePath is None:
            filePath = Path.home() / ".memory_game" / "best_scores.json"
        self._filePath = Path(filePath)

    def _read(self) -> dict:
        try:
            with open(self._filePath, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def load(self, d: Difficulty) -> Optional[Score]:
        entry = self._read().get(d.name)
        try:
            return Score(int(entry["moves"]), int(entry["seconds"]))
        except (KeyError, TypeError, ValueError):
            return None

    def save(self, d: Difficulty, s: Score) -> None:
        data = self._read()
        data[d.name] = {"moves": s.moves, "seconds": s.seconds}
        self._filePath.parent.mkdir(parents=True, exist_ok=True)
        with open(self._filePath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def updateIfBest(self, d: Difficulty, s: Score) -> bool:
        if s.isBetterThan(self.load(d)):
            self.save(d, s)
            return True
        return False
