import random
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from model.board import Board
from model.card import CardState
from model.difficulty import Difficulty
from model.game import Game, GameListener, GameState, SYMBOLS
from model.score import Score
from model.score_manager import ScoreManager


class ManualScheduler:
    """Stocke les actions planifiées ; on les exécute à la main."""
    def __init__(self):
        self.pending = []

    def __call__(self, delay_ms, callback):
        self.pending.append(callback)

    def run_all(self):
        tasks, self.pending = self.pending, []
        for task in tasks:
            task()


class Recorder(GameListener):
    def __init__(self):
        self.won = []
        self.times = []

    def onGameWon(self, s, newRecord):
        self.won.append((s, newRecord))

    def onTimeChanged(self, seconds):
        self.times.append(seconds)


def make_game(tmp, difficulty=Difficulty.EASY_4x4, seed=1):
    scheduler = ManualScheduler()
    game = Game(ScoreManager(Path(tmp) / "scores.json"), scheduler, random.Random(seed))
    game.newGame(difficulty)
    return game, scheduler


def find_pair(game):
    cards = game.board.getCards()
    for i, a in enumerate(cards):
        for j in range(i + 1, len(cards)):
            if a.symbol == cards[j].symbol:
                return i, j
    raise AssertionError


def find_mismatch(game):
    cards = game.board.getCards()
    for j in range(1, len(cards)):
        if cards[0].symbol != cards[j].symbol:
            return 0, j
    raise AssertionError


class DifficultyTests(unittest.TestCase):
    def test_size_and_pair_count(self):
        self.assertEqual(Difficulty.EASY_4x4.size(), 4)
        self.assertEqual(Difficulty.EASY_4x4.pairCount(), 8)
        self.assertEqual(Difficulty.HARD_6x6.size(), 6)
        self.assertEqual(Difficulty.HARD_6x6.pairCount(), 18)


class BoardTests(unittest.TestCase):
    def test_sizes_and_pairs(self):
        for diff, total in ((Difficulty.EASY_4x4, 16), (Difficulty.HARD_6x6, 36)):
            board = Board(diff, SYMBOLS, random.Random(0))
            self.assertEqual(len(board.getCards()), total)
            counts = Counter(c.symbol for c in board.getCards())
            self.assertEqual(len(counts), total // 2)
            self.assertTrue(all(n == 2 for n in counts.values()))

    def test_shuffle_differs(self):
        a = [c.symbol for c in Board(Difficulty.EASY_4x4, SYMBOLS, random.Random(1)).getCards()]
        b = [c.symbol for c in Board(Difficulty.EASY_4x4, SYMBOLS, random.Random(2)).getCards()]
        self.assertNotEqual(a, b)


class GameTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_matching_pair(self):
        game, _ = make_game(self.tmp)
        i, j = find_pair(game)
        game.selectCard(i)
        game.selectCard(j)
        self.assertEqual(game.getMoves(), 1)
        self.assertEqual(game.board.getCard(i).state, CardState.MATCHED)
        self.assertEqual(game.board.getCard(j).state, CardState.MATCHED)

    def test_mismatch_is_hidden_after_delay(self):
        game, scheduler = make_game(self.tmp)
        i, j = find_mismatch(game)
        game.selectCard(i)
        game.selectCard(j)
        self.assertEqual(game.state, GameState.CHECKING)
        self.assertEqual(game.board.getCard(j).state, CardState.REVEALED)
        scheduler.run_all()
        self.assertEqual(game.board.getCard(i).state, CardState.HIDDEN)
        self.assertEqual(game.board.getCard(j).state, CardState.HIDDEN)
        self.assertEqual(game.state, GameState.PLAYING)

    def test_clicks_ignored(self):
        game, scheduler = make_game(self.tmp)
        i, j = find_mismatch(game)
        game.selectCard(i)
        game.selectCard(i)                  # déjà retournée
        self.assertEqual(game.getMoves(), 0)
        game.selectCard(j)                  # 2e carte -> comparaison
        other = next(k for k in range(16) if k not in (i, j))
        game.selectCard(other)              # pendant CHECKING
        self.assertEqual(game.board.getCard(other).state, CardState.HIDDEN)
        self.assertEqual(game.getMoves(), 1)

    def test_new_game_cancels_pending_resolution(self):
        game, scheduler = make_game(self.tmp)
        i, j = find_mismatch(game)
        game.selectCard(i)
        game.selectCard(j)
        game.newGame(Difficulty.EASY_4x4)
        scheduler.run_all()                 # ne doit pas planter
        self.assertEqual(game.getMoves(), 0)
        self.assertEqual(game.state, GameState.READY)

    def play_to_victory(self, game):
        seen = {}
        for index, card in enumerate(game.board.getCards()):
            if card.symbol in seen:
                game.selectCard(seen[card.symbol])
                game.selectCard(index)
            else:
                seen[card.symbol] = index

    def test_victory_and_best_score(self):
        game, _ = make_game(self.tmp)
        rec = Recorder()
        game.addListener(rec)
        self.play_to_victory(game)
        self.assertEqual(game.state, GameState.WON)
        self.assertTrue(game.isWon())
        self.assertEqual(len(rec.won), 1)
        score, record = rec.won[0]
        self.assertEqual(score.moves, 8)
        self.assertTrue(record)
        self.assertEqual(game.getBestScore(), Score(8, score.seconds))

    def test_tick_notifies_elapsed_time(self):
        now = [0.0]
        game = Game(ScoreManager(Path(self.tmp) / "s.json"), ManualScheduler(),
                    random.Random(1), clock=lambda: now[0])
        game.newGame(Difficulty.EASY_4x4)
        rec = Recorder()
        game.addListener(rec)
        game.selectCard(0)                  # démarre le chrono
        now[0] = 5.0
        game.tick()
        self.assertEqual(rec.times[-1], 5)

    def test_worse_score_is_not_a_record(self):
        manager = ScoreManager(Path(self.tmp) / "s.json")
        self.assertTrue(manager.updateIfBest(Difficulty.EASY_4x4, Score(10, 30)))
        self.assertFalse(manager.updateIfBest(Difficulty.EASY_4x4, Score(12, 10)))
        self.assertTrue(manager.updateIfBest(Difficulty.EASY_4x4, Score(10, 20)))
        self.assertIsNone(manager.load(Difficulty.HARD_6x6))


class ScoreTests(unittest.TestCase):
    def test_ordering(self):
        self.assertTrue(Score(5, 50).isBetterThan(None))
        self.assertTrue(Score(5, 50).isBetterThan(Score(6, 10)))
        self.assertTrue(Score(5, 10).isBetterThan(Score(5, 50)))
        self.assertFalse(Score(5, 50).isBetterThan(Score(5, 50)))

    def test_corrupt_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text("{pas du json", encoding="utf-8")
            self.assertIsNone(ScoreManager(path).load(Difficulty.EASY_4x4))


if __name__ == "__main__":
    unittest.main()
