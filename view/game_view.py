"""Vue Tkinter : grille, statistiques et message de victoire."""
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional

from model.board import Board
from model.card import Card
from model.difficulty import Difficulty
from model.game import GameListener
from model.score import Score
from view.card_widget import CardWidget


class GameView(GameListener):
    BG = "#F4F5F8"
    NAVY = "#1B2A4A"
    COLORS = ["#E05A6D", "#F2B01E", "#2E86DE", "#27AE60", "#8E44AD", "#E67E22"]

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Memory")
        self.root.configure(bg=self.BG)
        self.root.minsize(460, 540)
        self.root.geometry("640x720")

        # Callbacks branchés par le contrôleur
        self.onCardClicked: Callable[[int], None] = lambda index: None
        self.onNewGame: Callable[[Difficulty], None] = lambda difficulty: None

        self._board: Optional[Board] = None
        self._cards = []
        self._moves = 0
        self._seconds = 0
        self._buildTopBar()

        self._grid = tk.Frame(self.root, bg=self.BG)
        self._grid.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    # ----- Construction de l'interface -----
    def _buildTopBar(self) -> None:
        bar = tk.Frame(self.root, bg=self.BG)
        bar.pack(fill="x", padx=12, pady=12)

        self._combo = ttk.Combobox(bar, state="readonly", width=12,
                                   values=[f"{d.size()} × {d.size()}" for d in Difficulty])
        self._combo.current(0)
        self._combo.bind("<<ComboboxSelected>>",
                         lambda _e: self.onNewGame(self.selectedDifficulty()))
        self._combo.pack(side="left")

        tk.Button(bar, text="Nouvelle partie", bg=self.NAVY, fg="white",
                  activebackground="#2C4070", activeforeground="white",
                  relief="flat", padx=12, pady=4,
                  command=lambda: self.onNewGame(self.selectedDifficulty())
                  ).pack(side="left", padx=8)

        stat = dict(bg=self.BG, fg=self.NAVY, font=("Helvetica", 11, "bold"))
        self._best_label = tk.Label(bar, text="Meilleur : -", **stat)
        self._moves_label = tk.Label(bar, text="Coups : 0", **stat)
        self._time_label = tk.Label(bar, text="Temps : 00:00", **stat)
        for label in (self._best_label, self._moves_label, self._time_label):
            label.pack(side="right", padx=6)

    def selectedDifficulty(self) -> Difficulty:
        return list(Difficulty)[self._combo.current()]

    # ----- Méthodes utilisées par le contrôleur -----
    def schedule(self, delay_ms: int, callback: Callable[[], None]) -> None:
        """Planifie une action sans bloquer l'interface."""
        self.root.after(delay_ms, callback)

    def run(self) -> None:
        self.root.mainloop()

    # ----- Affichage (UML : render, animateFlip, showStats, showVictory) -----
    def render(self, b: Board) -> None:
        self._board = b
        for widget in self._cards:
            widget.destroy()
        self._cards = []

        for i in range(6):                      # réinitialise les anciennes lignes/colonnes
            self._grid.rowconfigure(i, weight=0, uniform="")
            self._grid.columnconfigure(i, weight=0, uniform="")
        for i in range(b.size):
            self._grid.rowconfigure(i, weight=1, uniform="cell")
            self._grid.columnconfigure(i, weight=1, uniform="cell")

        colors = {}
        for index, card in enumerate(b.getCards()):
            symbol = card.symbol
            if symbol not in colors:
                colors[symbol] = self.COLORS[len(colors) % len(self.COLORS)]
            widget = CardWidget(self._grid, index, symbol, colors[symbol],
                                lambda i: self.onCardClicked(i), self.BG)
            widget.grid(row=index // b.size, column=index % b.size,
                        padx=4, pady=4, sticky="nsew")
            self._cards.append(widget)

    def animateFlip(self, index: int) -> None:
        if self._board is None:
            return
        self._cards[index].set_state(self._board.getCard(index).state)

    def showStats(self, moves: int, seconds: int) -> None:
        self._moves_label.config(text=f"Coups : {moves}")
        self._time_label.config(text=f"Temps : {seconds // 60:02d}:{seconds % 60:02d}")

    def showVictory(self, s: Score, record: bool) -> None:
        message = f"Bravo ! Vous avez gagné en {s.moves} coups et {s.seconds} secondes."
        if record:
            message += "\n\nNouveau record !"
        # Petit délai pour laisser finir l'animation de la dernière paire.
        self.root.after(450, lambda: messagebox.showinfo("Victoire", message))

    def showBest(self, best: Optional[Score]) -> None:
        text = "Meilleur : -" if best is None else f"Meilleur : {best.moves} coups / {best.seconds} s"
        self._best_label.config(text=text)

    # ----- GameListener (Observer) -----
    def onCardChanged(self, index: int, c: Card) -> None:
        self.animateFlip(index)

    def onMovesChanged(self, moves: int) -> None:
        self._moves = moves
        self.showStats(self._moves, self._seconds)

    def onTimeChanged(self, seconds: int) -> None:
        self._seconds = seconds
        self.showStats(self._moves, self._seconds)

    def onGameWon(self, s: Score, newRecord: bool) -> None:
        self.showVictory(s, newRecord)
        if newRecord:
            self.showBest(s)
