"""Unit tests for SnakeGame core logic."""

import random
import unittest

from snake_game import DOWN, GRID_HEIGHT, GRID_WIDTH, LEFT, RIGHT, UP, SnakeGame


class TestSnakeGame(unittest.TestCase):
    def test_default_dimensions(self) -> None:
        game = SnakeGame(rng=random.Random(42))
        self.assertEqual(GRID_WIDTH, 25)
        self.assertEqual(GRID_HEIGHT, 35)
        self.assertEqual(game.width, 25)
        self.assertEqual(game.height, 35)

    def test_initial_state(self) -> None:
        game = SnakeGame(width=10, height=10, rng=random.Random(42))
        self.assertEqual(game.snake, [(5, 5), (4, 5), (3, 5)])
        self.assertEqual(game.direction, RIGHT)
        self.assertEqual(game.score, 0)
        self.assertFalse(game.game_over)
        self.assertIsNotNone(game.food)
        self.assertNotIn(game.food, game.snake)

    def test_move_and_queued_turns_prevent_reversal(self) -> None:
        game = SnakeGame(width=10, height=10, rng=random.Random(1))
        game.food = (0, 0)

        # Direct 180-degree reversal is ignored.
        self.assertFalse(game.queue_direction(LEFT))

        # Rapid UP then LEFT within one tick is safe and executed over two ticks.
        self.assertTrue(game.queue_direction(UP))
        self.assertTrue(game.queue_direction(LEFT))

        self.assertTrue(game.step())
        self.assertEqual(game.snake[0], (5, 4))
        self.assertEqual(game.direction, UP)

        self.assertTrue(game.step())
        self.assertEqual(game.snake[0], (4, 4))
        self.assertEqual(game.direction, LEFT)

    def test_eat_food_grows_and_scores(self) -> None:
        game = SnakeGame(width=10, height=10, rng=random.Random(7))
        game.food = (6, 5)

        self.assertTrue(game.step())
        self.assertEqual(game.score, 1)
        self.assertEqual(game.high_score, 1)
        self.assertEqual(len(game.snake), 4)
        self.assertEqual(game.snake[0], (6, 5))
        self.assertIsNotNone(game.food)
        self.assertNotIn(game.food, game.snake)

    def test_wall_collision_ends_game(self) -> None:
        game = SnakeGame(width=6, height=6, rng=random.Random(2))
        game.food = (0, 0)
        game.snake = [(5, 2), (4, 2), (3, 2)]
        game.direction = RIGHT

        self.assertFalse(game.step())
        self.assertTrue(game.game_over)

    def test_self_collision_ends_game(self) -> None:
        game = SnakeGame(width=10, height=10, rng=random.Random(3))
        game.food = (0, 0)
        # Snake curled so moving DOWN hits its own body segment (5, 4).
        game.snake = [(5, 3), (6, 3), (6, 4), (5, 4), (4, 4)]
        game.direction = LEFT
        game.queue_direction(DOWN)

        self.assertFalse(game.step())
        self.assertTrue(game.game_over)

    def test_moving_into_vacating_tail_is_valid(self) -> None:
        game = SnakeGame(width=10, height=10, rng=random.Random(4))
        game.food = (0, 0)
        # 4-segment loop: head at (5, 3), tail at (5, 4); moving DOWN is safe.
        game.snake = [(5, 3), (6, 3), (6, 4), (5, 4)]
        game.direction = LEFT
        game.queue_direction(DOWN)

        self.assertTrue(game.step())
        self.assertFalse(game.game_over)
        self.assertEqual(game.snake[0], (5, 4))

    def test_reset_preserves_high_score(self) -> None:
        game = SnakeGame(width=10, height=10, rng=random.Random(5))
        game.food = (6, 5)
        game.step()
        self.assertEqual(game.high_score, 1)

        game.reset()
        self.assertEqual(game.score, 0)
        self.assertEqual(game.high_score, 1)
        self.assertFalse(game.game_over)


if __name__ == "__main__":
    unittest.main()
