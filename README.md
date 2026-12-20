# Memory (Python / Tkinter)

Jeu de mémoire : retrouvez toutes les paires de cartes en un minimum de coups.

## Fonctionnalités
- Deux tailles de grille : 4 × 4 (8 paires) et 6 × 6 (18 paires)
- Animation de retournement des cartes
- Compteur de coups et chronomètre
- Meilleur score sauvegardé par difficulté (`~/.memory_game/best_scores.json`)

## Architecture
MVC avec le patron Observer :
- `model/` : logique du jeu (Game, Board, Card, GameTimer, Score, ScoreManager)
- `view/` : interface Tkinter (GameView, CardWidget)
- `controller/` : liaison vue / modèle (GameController)
- `tests/` : tests unitaires

## Lancer le jeu
```bash
python main.py
```

## Lancer les tests
```bash
python -m unittest discover -s tests -t .
```

## Prérequis
Python 3.8+ (Tkinter est inclus avec Python sur Windows et macOS ; sous Linux : `sudo apt install python3-tk`).
