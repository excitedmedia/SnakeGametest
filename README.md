# Snake Game (Python + Tkinter)

A simple, classic Snake desktop game written in pure Python using the built-in `tkinter` library—no external dependencies required.

## Features

- Classic 25×35 grid gameplay with smooth keyboard input buffering (prevents accidental 180° self-collisions on quick turns)
- Gradual speed increase as your score grows
- Live score and session best score tracking
- Pause/resume and instant restart overlays

## Requirements

- Python 3.8+ with `tkinter` enabled (included with standard Python installers on Windows and macOS; on some Linux distributions install `python3-tk`)

## How to Run

From this project directory, run:

```bash
python snake_game.py
```

*(If `python` is not on your `PATH`, use `py snake_game.py` or `python3 snake_game.py`.)*

## Controls

| Key | Action |
| --- | --- |
| `Arrow Keys` or `W` `A` `S` `D` | Move Up / Left / Down / Right |
| `Space` or `P` | Pause / Resume |
| `R` | Restart game |
| `Enter` | Restart after Game Over |

## Project Files

- `snake_game.py` — Game logic (`SnakeGame`) and Tkinter GUI (`SnakeApp`)
- `test_snake_game.py` — Unit tests for the core game rules
- `README.md` — Project documentation

## Running Tests

Run the unit tests with:

```bash
python -m unittest test_snake_game.py -v
```
