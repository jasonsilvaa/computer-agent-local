# computer-agent-local/tools/computer.py
"""
Computer control tools: screenshots, mouse, and keyboard.
Uses PyAutoGUI for safe, local automation on Windows.
"""

import logging
import os
from pathlib import Path

from smolagents import Tool

logger = logging.getLogger(__name__)


class TakeScreenshotTool(Tool):
    """
    Captures the current screen and saves it to a file.
    """

    name = "take_screenshot"
    description = """
    Takes a screenshot of the entire screen and saves it to a file.
    Returns the absolute path to the saved image file (PNG format).
    Use this when the user asks to capture the screen, take a screenshot, or save what's on screen.
    """
    inputs = {
        "filepath": {
            "type": "string",
            "description": "Optional path where to save the screenshot. If not provided, saves to a temp file in the current directory.",
            "nullable": True,
        }
    }
    output_type = "string"

    def forward(self, filepath: str = "") -> str:
        try:
            import pyautogui

            # PyAutoGUI fails on some systems without a display; use fail-safe
            pyautogui.FAILSAFE = True
            if filepath and filepath.strip():
                path = Path(filepath.strip())
            else:
                path = Path("screenshot.png").resolve()
            path.parent.mkdir(parents=True, exist_ok=True)
            screenshot = pyautogui.screenshot()
            screenshot.save(str(path))
            logger.info("Screenshot saved to %s", path)
            return str(path)
        except Exception as e:
            logger.exception("take_screenshot failed: %s", e)
            return f"Error taking screenshot: {e}"


class MoveMouseTool(Tool):
    """
    Moves the mouse cursor to the given coordinates or center of screen.
    """

    name = "move_mouse"
    description = """
    Moves the mouse cursor to the specified (x, y) position on the screen.
    Coordinates are in pixels; (0,0) is top-left. Use 'center' for x and y to move to screen center.
    Use this when the user asks to move the mouse, point to something, or position the cursor.
    """
    inputs = {
        "x": {
            "type": "integer",
            "description": "X coordinate in pixels, or use a large number and y_center=true for center.",
        },
        "y": {
            "type": "integer",
            "description": "Y coordinate in pixels.",
        },
    }
    output_type = "string"

    def forward(self, x: int, y: int) -> str:
        try:
            import pyautogui

            pyautogui.FAILSAFE = True
            # Allow "center" by passing half of screen size (agent can get size via optional tool)
            screen_w, screen_h = pyautogui.size()
            if x >= screen_w or y >= screen_h:
                x = screen_w // 2
                y = screen_h // 2
            pyautogui.moveTo(x, y, duration=0.2)
            logger.info("Mouse moved to (%s, %s)", x, y)
            return f"Mouse moved to ({x}, {y})"
        except Exception as e:
            logger.exception("move_mouse failed: %s", e)
            return f"Error moving mouse: {e}"


class MouseClickTool(Tool):
    """
    Performs a mouse click at the current cursor position.
    """

    name = "mouse_click"
    description = """
    Clicks the mouse at the current cursor position. Optional button: 'left', 'right', or 'middle'.
    Use after move_mouse if the user wants to click on something.
    """
    inputs = {
        "button": {
            "type": "string",
            "description": "Which button to click: 'left', 'right', or 'middle'. Default is 'left'.",
            "nullable": True,
        },
    }
    output_type = "string"

    def forward(self, button: str = "left") -> str:
        try:
            import pyautogui

            pyautogui.FAILSAFE = True
            b = (button or "left").strip().lower()
            if b not in ("left", "right", "middle"):
                b = "left"
            pyautogui.click(button=b)
            logger.info("Mouse clicked: %s", b)
            return f"Clicked {b} button"
        except Exception as e:
            logger.exception("mouse_click failed: %s", e)
            return f"Error clicking: {e}"


class TypeTextTool(Tool):
    """
    Types a string using the keyboard (at current focus).
    """

    name = "type_text"
    description = """
    Types the given text using the keyboard at the current focus (e.g. in a text field).
    Use after moving/clicking to an input. Avoid special keys; for that use press_key if available.
    """
    inputs = {
        "text": {
            "type": "string",
            "description": "The text to type. Keep it plain; avoid newlines unless needed.",
        },
    }
    output_type = "string"

    def forward(self, text: str) -> str:
        try:
            import pyautogui

            pyautogui.FAILSAFE = True
            if not text:
                return "No text to type"
            pyautogui.write(text, interval=0.05)
            logger.info("Typed text (length %d)", len(text))
            return f"Typed {len(text)} characters"
        except Exception as e:
            logger.exception("type_text failed: %s", e)
            return f"Error typing: {e}"


class GetScreenSizeTool(Tool):
    """
    Returns the screen size in pixels (width, height). Useful for centering the mouse.
    """

    name = "get_screen_size"
    description = """
    Returns the screen size as width and height in pixels. Use this to compute center (width/2, height/2)
    for move_mouse when the user asks to move to the center of the screen.
    """
    inputs = {}  # no arguments
    output_type = "string"

    def forward(self) -> str:
        try:
            import pyautogui

            w, h = pyautogui.size()
            msg = f"Screen size: width={w}, height={h}. Center is ({w // 2}, {h // 2})"
            logger.info("%s", msg)
            return msg
        except Exception as e:
            logger.exception("get_screen_size failed: %s", e)
            return f"Error getting screen size: {e}"


# Export tool instances for the agent
def get_computer_tools():
    """Return list of computer control tool instances."""
    return [
        TakeScreenshotTool(),
        MoveMouseTool(),
        MouseClickTool(),
        TypeTextTool(),
        GetScreenSizeTool(),
    ]
