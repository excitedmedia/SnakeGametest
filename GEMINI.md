# Project Instructions

## Overview

This workspace contains a pure-Python Snake desktop game built with the Python standard library (`tkinter` for the GUI, `unittest` for tests) with no external dependencies.

## Project Structure

- `snake_game.py` — Core game logic (`SnakeGame`) and Tkinter UI (`SnakeApp`).
- `test_snake_game.py` — Unit tests for `SnakeGame` rules and state transitions.
- `README.md` — User documentation, controls, and run/test commands.

## Environment & Commands

- In this environment, bare `python` may resolve to `C:\Users\Elias\AppData\Local\Microsoft\WindowsApps\python.exe` before the Python installation at `C:\Users\Elias\AppData\Local\Python\bin\python.exe`.
- Run tests:
  ```powershell
  & "C:\Users\Elias\AppData\Local\Python\bin\python.exe" -m unittest test_snake_game.py -v
  ```
- Launch the game:
  ```powershell
  & "C:\Users\Elias\AppData\Local\Python\bin\python.exe" snake_game.py
  ```

## Guidelines

- **Separation of concerns**: Keep simulation rules and state in `SnakeGame` independent of `tkinter` so game logic remains testable without a display.
- **No external dependencies**: Stick to the Python standard library unless explicitly asked otherwise.
- **Keep docs and tests in sync**: Update `test_snake_game.py` and `README.md` whenever changing gameplay mechanics, controls, or entry points, and run the `unittest` suite after every code change.
