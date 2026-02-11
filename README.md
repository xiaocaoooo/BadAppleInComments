# Bad Apple in Comments 🍎

Play the "Bad Apple!!" animation inside your Python source code comments! This project extracts frames from a video, converts them to ASCII art, and continuously updates a Python file's docstring to create an animation effect visible in your code editor.

## Features

- **Video to ASCII**: Converts video frames into text-based art.
- **In-Code Playback**: Plays the animation directly inside the docstring of a Python function in `viewer.py`.
- **Text File Playback**: Optionally plays the animation in a plain text file (`screen.txt`).

## Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) (recommended for dependency management) or pip.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/bad-apple-in-comments.git
    cd bad_apple_in_comments
    ```

2.  **Install dependencies:**

    Using `uv`:
    ```bash
    uv sync
    ```

    Using `pip`:
    ```bash
    pip install opencv-python pillow numpy
    ```

## Usage

Follow these steps to generate and play the animation.

### 1. Extract Frames

Extract frames from the source video (`assets/bad_apple.mp4`) into image files.

```bash
uv run extract_frames.py
# or with python
python extract_frames.py
```
This will create a `temp/frames` directory.

### 2. Convert to ASCII

Convert the extracted image frames into text frames.

```bash
uv run convert_to_text.py
# or with python
python convert_to_text.py
```
This will create a `temp/text` directory with ASCII art files.

### 3. Play the Animation

#### Mode A: Play in Comments (The Cool Way)

This script continuously updates `viewer.py` with the next frame of the animation inside the `fibonacci` function's docstring.

1.  Open `viewer.py` in a text editor that supports auto-reloading (like VS Code, PyCharm, or Sublime Text).
2.  Run the player script:
    ```bash
    uv run play_in_comment.py
    # or with python
    python play_in_comment.py
    ```
3.  Watch `viewer.py` in your editor as the docstring animates!

#### Mode B: Play in Text File

This updates `screen.txt` continuously.

1.  Open `screen.txt` in your editor.
2.  Run:
    ```bash
    uv run play_video.py
    # or with python
    python play_video.py
    ```

## Notes

- **Performance**: The playback speed depends on your disk I/O and how fast your editor can reload the file.
- **Adjusting Size**: You can adjust the `width` parameter in `convert_to_text.py` to change the resolution of the ASCII art.
