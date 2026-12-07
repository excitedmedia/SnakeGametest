"""Simple Snake game built with Python and Tkinter."""

from __future__ import annotations

import random
import tkinter as tk
from collections import deque
from typing import Deque, Dict, List, Optional, Tuple

Point = Tuple[int, int]
Direction = Tuple[int, int]

GRID_WIDTH = 25
GRID_HEIGHT = 35
CELL_SIZE = 24
BASE_TICK_MS = 125
MIN_TICK_MS = 65
SPEED_STEP_MS = 2

UP: Direction = (0, -1)
DOWN: Direction = (0, 1)
LEFT: Direction = (-1, 0)
RIGHT: Direction = (1, 0)

KEY_TO_DIRECTION: Dict[str, Direction] = {
    "Up": UP,
    "w": UP,
    "W": UP,
    "Down": DOWN,
    "s": DOWN,
    "S": DOWN,
    "Left": LEFT,
    "a": LEFT,
    "A": LEFT,
    "Right": RIGHT,
    "d": RIGHT,
    "D": RIGHT,
}


class SnakeGame:
    """Core state and rules for the Snake game, independent of the UI."""

    def __init__(
        self,
        width: int = GRID_WIDTH,
        height: int = GRID_HEIGHT,
        rng: Optional[random.Random] = None,
    ) -> None:
        if width < 5 or height < 5:
            raise ValueError("Grid dimensions must be at least 5x5.")
        self.width = width
        self.height = height
        self._rng = rng or random.Random()
        self.high_score = 0
        self.snake: List[Point] = []
        self.direction: Direction = RIGHT
        self._direction_queue: Deque[Direction] = deque(maxlen=2)
        self.food: Optional[Point] = None
        self.score = 0
        self.game_over = False
        self.won = False
        self.reset()

    def reset(self) -> None:
        """Reset the board for a new game while keeping the session high score."""
        cx = self.width // 2
        cy = self.height // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = RIGHT
        self._direction_queue.clear()
        self.score = 0
        self.game_over = False
        self.won = False
        self.spawn_food()

    def queue_direction(self, new_direction: Direction) -> bool:
        """Queue a turn if it is neither identical nor a 180-degree reversal."""
        if self.game_over:
            return False
        reference = (
            self._direction_queue[-1] if self._direction_queue else self.direction
        )
        if new_direction == reference:
            return False
        if (
            new_direction[0] + reference[0] == 0
            and new_direction[1] + reference[1] == 0
        ):
            return False
        if len(self._direction_queue) >= 2:
            return False
        self._direction_queue.append(new_direction)
        return True

    def spawn_food(self) -> Optional[Point]:
        """Place food on a random unoccupied cell, or mark victory if full."""
        occupied = set(self.snake)
        available = [
            (x, y)
            for x in range(self.width)
            for y in range(self.height)
            if (x, y) not in occupied
        ]
        if not available:
            self.food = None
            self.won = True
            self.game_over = True
            return None
        self.food = self._rng.choice(available)
        return self.food

    def step(self) -> bool:
        """Advance the simulation by one tick. Returns False when game is over."""
        if self.game_over:
            return False

        if self._direction_queue:
            self.direction = self._direction_queue.popleft()

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        if not (0 <= new_head[0] < self.width and 0 <= new_head[1] < self.height):
            self.game_over = True
            return False

        will_eat = new_head == self.food
        # Moving onto the current tail tip is safe when not growing, since it vacates.
        body_to_check = self.snake if will_eat else self.snake[:-1]
        if new_head in body_to_check:
            self.game_over = True
            return False

        self.snake.insert(0, new_head)
        if will_eat:
            self.score += 1
            if self.score > self.high_score:
                self.high_score = self.score
            self.spawn_food()
        else:
            self.snake.pop()

        return True

    @property
    def tick_ms(self) -> int:
        """Return the current tick interval in milliseconds."""
        return max(MIN_TICK_MS, BASE_TICK_MS - self.score * SPEED_STEP_MS)


class SnakeApp:
    """Tkinter GUI wrapper around SnakeGame."""

    BG_COLOR = "#111827"
    GRID_COLOR = "#1f2937"
    HEADER_COLOR = "#0f172a"
    SNAKE_HEAD_COLOR = "#4ade80"
    SNAKE_BODY_COLOR = "#22c55e"
    FOOD_COLOR = "#ef4444"
    TEXT_COLOR = "#f8fafc"
    MUTED_TEXT_COLOR = "#94a3b8"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Snake")
        self.root.resizable(False, False)
        self.root.configure(bg=self.HEADER_COLOR)

        self.game = SnakeGame()
        self.paused = False
        self._after_id: Optional[str] = None

        canvas_w = self.game.width * CELL_SIZE
        canvas_h = self.game.height * CELL_SIZE

        header = tk.Frame(root, bg=self.HEADER_COLOR, padx=12, pady=8)
        header.pack(fill=tk.X)

        self.score_var = tk.StringVar()
        self.status_var = tk.StringVar()

        tk.Label(
            header,
            textvariable=self.score_var,
            font=("Segoe UI", 12, "bold"),
            fg=self.TEXT_COLOR,
            bg=self.HEADER_COLOR,
        ).pack(side=tk.LEFT)

        tk.Label(
            header,
            textvariable=self.status_var,
            font=("Segoe UI", 10),
            fg=self.MUTED_TEXT_COLOR,
            bg=self.HEADER_COLOR,
        ).pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(
            root,
            width=canvas_w,
            height=canvas_h,
            bg=self.BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack()

        self.root.bind("<KeyPress>", self._on_key_press)
        self._draw()
        self._schedule_next_tick()

    def _on_key_press(self, event: tk.Event) -> None:
        key = event.keysym
        if key in KEY_TO_DIRECTION:
            if not self.paused:
                self.game.queue_direction(KEY_TO_DIRECTION[key])
            return

        if key in ("space", "p", "P"):
            if not self.game.game_over:
                self.paused = not self.paused
                self._draw()
        elif key in ("r", "R") or (key == "Return" and self.game.game_over):
            self._restart()

    def _restart(self) -> None:
        self.paused = False
        self.game.reset()
        self._draw()
        self._schedule_next_tick()

    def _schedule_next_tick(self) -> None:
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
        self._after_id = self.root.after(self.game.tick_ms, self._tick)

    def _tick(self) -> None:
        self._after_id = None
        if not self.paused and not self.game.game_over:
            self.game.step()
        self._draw()
        if not self.game.game_over:
            self._schedule_next_tick()

    def _draw(self) -> None:
        self.score_var.set(
            f"Score: {self.game.score}    Best: {self.game.high_score}"
        )
        if self.game.game_over:
            self.status_var.set("Press R or Enter to restart")
        elif self.paused:
            self.status_var.set("Paused (Space/P to resume)")
        else:
            self.status_var.set("Arrows/WASD: Move  |  Space: Pause  |  R: Restart")

        self.canvas.delete("all")
        self._draw_grid()
        self._draw_food()
        self._draw_snake()

        if self.paused and not self.game.game_over:
            self._draw_overlay("PAUSED", "Press Space or P to continue")
        elif self.game.game_over:
            title = "YOU WIN!" if self.game.won else "GAME OVER"
            self._draw_overlay(
                title,
                f"Final Score: {self.game.score}  •  Press R or Enter",
            )

    def _draw_grid(self) -> None:
        w = self.game.width * CELL_SIZE
        h = self.game.height * CELL_SIZE
        for x in range(0, w, CELL_SIZE):
            self.canvas.create_line(x, 0, x, h, fill=self.GRID_COLOR)
        for y in range(0, h, CELL_SIZE):
            self.canvas.create_line(0, y, w, y, fill=self.GRID_COLOR)

    def _draw_food(self) -> None:
        if self.game.food is None:
            return
        fx, fy = self.game.food
        pad = 3
        x1 = fx * CELL_SIZE + pad
        y1 = fy * CELL_SIZE + pad
        x2 = (fx + 1) * CELL_SIZE - pad
        y2 = (fy + 1) * CELL_SIZE - pad
        self.canvas.create_oval(
            x1, y1, x2, y2, fill=self.FOOD_COLOR, outline="#fca5a5", width=1
        )

    def _draw_snake(self) -> None:
        for index, (sx, sy) in enumerate(self.game.snake):
            pad = 1 if index == 0 else 2
            x1 = sx * CELL_SIZE + pad
            y1 = sy * CELL_SIZE + pad
            x2 = (sx + 1) * CELL_SIZE - pad
            y2 = (sy + 1) * CELL_SIZE - pad
            color = self.SNAKE_HEAD_COLOR if index == 0 else self.SNAKE_BODY_COLOR
            self.canvas.create_rectangle(
                x1, y1, x2, y2, fill=color, outline=self.BG_COLOR, width=1
            )
            if index == 0:
                self._draw_eyes(x1, y1, x2, y2)

    def _draw_eyes(self, x1: int, y1: int, x2: int, y2: int) -> None:
        dx, dy = self.game.direction
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        forward = 4
        side = 4
        if dx != 0:
            ex = cx + dx * forward
            eyes = [(ex, cy - side), (ex, cy + side)]
        else:
            ey = cy + dy * forward
            eyes = [(cx - side, ey), (cx + side, ey)]
        for ex, ey in eyes:
            self.canvas.create_oval(
                ex - 2, ey - 2, ex + 2, ey + 2, fill="#052e16", outline=""
            )

    def _draw_overlay(self, title: str, subtitle: str) -> None:
        w = self.game.width * CELL_SIZE
        h = self.game.height * CELL_SIZE
        self.canvas.create_rectangle(
            w * 0.12,
            h * 0.36,
            w * 0.88,
            h * 0.64,
            fill="#020617",
            outline="#334155",
            width=2,
        )
        self.canvas.create_text(
            w / 2,
            h * 0.45,
            text=title,
            fill=self.TEXT_COLOR,
            font=("Segoe UI", 22, "bold"),
        )
        self.canvas.create_text(
            w / 2,
            h * 0.56,
            text=subtitle,
            fill=self.MUTED_TEXT_COLOR,
            font=("Segoe UI", 11),
        )


def main() -> None:
    """Launch the Snake desktop window."""
    root = tk.Tk()
    SnakeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
