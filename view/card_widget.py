"""Widget d'une carte avec animation de retournement (~300 ms)."""
import time
import tkinter as tk
from typing import Callable

from model.card import CardState


class CardWidget(tk.Canvas):
    FLIP_SECONDS = 0.3
    NAVY = "#1B2A4A"
    FRONT = "#F8F8FB"
    BORDER_NORMAL = "#E08A8A"
    BORDER_MATCHED = "#FFD966"

    def __init__(self, master, index: int, symbol: str, color: str,
                 on_click: Callable[[int], None], bg: str, size: int = 84):
        super().__init__(master, width=size, height=size, bg=bg,
                         highlightthickness=0, cursor="hand2")
        self._symbol = symbol
        self._color = color
        self._face_up = False
        self._old_face = False
        self._matched = False
        self._anim_start = None
        self._after_id = None

        self.bind("<Button-1>", lambda _e: on_click(index))
        self.bind("<Configure>", lambda _e: self._redraw())

    # ----- API publique -----
    def set_state(self, state: CardState, animate: bool = True) -> None:
        face_up = state != CardState.HIDDEN
        self._matched = state == CardState.MATCHED
        if face_up != self._face_up:
            self._old_face = self._face_up
            self._face_up = face_up
            if animate:
                self._anim_start = time.monotonic()
                if self._after_id is None:
                    self._step()
                return
        self._redraw()

    def destroy(self) -> None:
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None
        super().destroy()

    # ----- Animation -----
    def _step(self) -> None:
        self._after_id = None
        if self._anim_start is None:
            return
        if time.monotonic() - self._anim_start >= self.FLIP_SECONDS:
            self._anim_start = None
        self._redraw()
        if self._anim_start is not None:
            self._after_id = self.after(16, self._step)

    # ----- Dessin -----
    def _round_rect(self, x1, y1, x2, y2, r, **kw):
        r = max(1, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
               x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
               x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.create_polygon(pts, smooth=True, **kw)

    def _redraw(self) -> None:
        w, h = self.winfo_width(), self.winfo_height()
        if w <= 1 or h <= 1:
            w, h = int(self["width"]), int(self["height"])

        face, sx = self._face_up, 1.0
        if self._anim_start is not None:
            t = min(1.0, (time.monotonic() - self._anim_start) / self.FLIP_SECONDS)
            if t < 0.5:
                face, sx = self._old_face, 1.0 - 2.0 * t
            else:
                face, sx = self._face_up, 2.0 * t - 1.0
        sx = max(sx, 0.03)

        pad = 4
        half = (w / 2 - pad) * sx          # compression horizontale = effet de flip
        x1, x2 = w / 2 - half, w / 2 + half
        y1, y2 = pad, h - pad
        font = ("Helvetica", max(10, int(min(w, h) * 0.4)), "bold")

        self.delete("all")
        if not face:
            self._round_rect(x1, y1, x2, y2, 12, fill=self.NAVY, outline=self.NAVY)
            if sx > 0.5:
                self.create_text(w / 2, h / 2, text="?", fill="#8C9BC0", font=font)
        else:
            border = self.BORDER_MATCHED if self._matched else self.BORDER_NORMAL
            self._round_rect(x1, y1, x2, y2, 12, fill=self.FRONT, outline=border, width=3)
            if sx > 0.5:
                self.create_text(w / 2, h / 2, text=self._symbol, fill=self._color, font=font)
