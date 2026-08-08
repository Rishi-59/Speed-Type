# Typing Speed Test

A lightweight desktop typing test built with Python and Tkinter. Start typing to begin a 30-second challenge, then review your speed and accuracy when the timer ends.

## Features

- Generates a shuffled set of 60 words from easy, technical, everyday, and challenge word banks
- Starts the countdown on the first typing action
- Highlights correct characters in green and incorrect characters in red
- Handles skipped letters, backspacing, and extra typed characters
- Shows words per minute (WPM), accuracy, and correct, incorrect, and extra character counts
- Includes a **Try Again** button to start a fresh test

## Requirements

- Python 3.12 or later
- Tkinter (included with most standard Python installations)

No third-party packages are required.

## Run the app

From the project directory, run:

```bash
python main.py
```

If you use [uv](https://docs.astral.sh/uv/), you can also run:

```bash
uv run main.py
```

## How scoring works

- The test lasts 30 seconds.
- WPM is calculated as completed words × 2, because the test duration is half a minute.
- Accuracy is calculated from correctly typed characters divided by all attempted characters, including incorrect and extra characters.
- Pressing Space skips any remaining letters in the current word and marks them incorrect.

## Project structure

```text
.
├── main.py       # Tkinter UI, typing logic, timer, scoring, and reset flow
├── words.py      # Word collections used to generate each test
├── pyproject.toml
└── uv.lock
```
