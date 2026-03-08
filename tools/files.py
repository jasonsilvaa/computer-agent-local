# computer-agent-local/tools/files.py
"""
File system tools: list directory contents and open files with the default application.
"""

import logging
import os
import subprocess
from pathlib import Path

from smolagents import Tool

logger = logging.getLogger(__name__)

# Restrict listing/opening to user-friendly directories to reduce risk
SAFE_ROOT_DRIVES = None  # None = allow current drive and user home only


def _normalize_path(path: str) -> Path:
    """Resolve to absolute path; prefer user home for '~' and relative paths."""
    s = (path or "").strip()
    if not s:
        return Path.cwd()
    p = Path(s).expanduser().resolve()
    return p


def _is_path_allowed(p: Path) -> bool:
    """Basic safety: avoid system dirs and restrict to common user locations on Windows."""
    try:
        resolved = p.resolve()
        # Allow current working directory and subdirs
        if resolved == Path.cwd() or resolved.is_relative_to(Path.cwd()):
            return True
        # Allow user home and subdirs
        if Path.home() in resolved.parents or resolved == Path.home():
            return True
        # Allow other drives' roots and first-level folders (e.g. D:\Projects)
        if resolved.drive and len(resolved.parts) <= 3:
            return True
        # Disallow system paths
        system = Path(os.environ.get("SystemRoot", "C:\\Windows"))
        if system in resolved.parents or resolved == system:
            return False
        program_files = Path(os.environ.get("ProgramFiles", "C:\\Program Files"))
        if program_files in resolved.parents or resolved == program_files:
            return False
        return True
    except Exception:
        return False


class ListFilesTool(Tool):
    """
    Lists files and folders in a given directory.
    """

    name = "list_files"
    description = """
    Lists the contents of a directory (files and subdirectories). Give the path to the folder,
    e.g. 'Documents', 'C:\\\\Users\\\\YourName\\\\Documents', or '~/Documents'.
    Use when the user asks to list files, show folder contents, or see what's in a directory.
    """
    inputs = {
        "directory": {
            "type": "string",
            "description": "Path to the directory to list (e.g. 'Documents', or full path like 'C:\\\\Users\\\\You\\\\Documents'). Empty for current directory.",
            "nullable": True,
        },
    }
    output_type = "string"

    def forward(self, directory: str = "") -> str:
        try:
            path = _normalize_path(directory or ".")
            if not path.exists():
                return f"Error: path does not exist: {path}"
            if not path.is_dir():
                return f"Error: not a directory: {path}"
            if not _is_path_allowed(path):
                return f"Error: access to that path is not allowed for safety."
            entries = []
            for e in sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                kind = "DIR " if e.is_dir() else "FILE"
                try:
                    size = e.stat().st_size if e.is_file() else 0
                    entries.append(f"  [{kind}] {e.name}  ({size} bytes)" if e.is_file() else f"  [{kind}] {e.name}")
                except OSError:
                    entries.append(f"  [{kind}] {e.name} (no access)")
            result = f"Contents of {path}:\n" + "\n".join(entries) if entries else f"Empty directory: {path}"
            logger.info("list_files: %s (%d entries)", path, len(entries))
            return result
        except Exception as e:
            logger.exception("list_files failed: %s", e)
            return f"Error listing files: {e}"


def _is_url(s: str) -> bool:
    """True if string looks like an HTTP/HTTPS URL."""
    s = (s or "").strip().lower()
    return s.startswith("http://") or s.startswith("https://")


class OpenFileTool(Tool):
    """
    Opens a file with the system default application (e.g. notepad for .txt).
    If the path is an URL (http:// or https://), opens it in the default browser.
    """

    name = "open_file"
    description = """
    Opens a file with the default Windows application, or opens a URL in the default browser
    if the path starts with http:// or https://. Use for local files or web links.
    """
    inputs = {
        "filepath": {
            "type": "string",
            "description": "Path to a local file (e.g. 'C:\\\\Users\\\\You\\\\file.txt') or a URL (e.g. 'https://example.com').",
        },
    }
    output_type = "string"

    def forward(self, filepath: str) -> str:
        try:
            path_str = (filepath or "").strip()
            if not path_str:
                return "Error: filepath or URL is empty."
            # URLs: open in default browser (reliable on Windows)
            if _is_url(path_str):
                import webbrowser
                webbrowser.open(path_str)
                logger.info("Opened URL in browser: %s", path_str)
                return f"Opened in browser: {path_str}"
            # Local file
            path = _normalize_path(path_str)
            if not path.exists():
                return f"Error: file does not exist: {path}"
            if path.is_dir():
                return "Error: path is a directory; use list_files for directories."
            if not _is_path_allowed(path):
                return "Error: opening that path is not allowed for safety."
            os.startfile(str(path))
            logger.info("Opened file: %s", path)
            return f"Opened: {path}"
        except Exception as e:
            logger.exception("open_file failed: %s", e)
            return f"Error opening file: {e}"


class OpenUrlTool(Tool):
    """
    Opens a URL in the default web browser. Use for search result links or any web page.
    """

    name = "open_url"
    description = """
    Opens the given URL in the default web browser. Use when the user or the agent
    wants to open a web page (e.g. result['url'] from web_search). Prefer this for links.
    """
    inputs = {
        "url": {
            "type": "string",
            "description": "The URL to open (e.g. 'https://example.com' or result['url']).",
        },
    }
    output_type = "string"

    def forward(self, url: str) -> str:
        try:
            import webbrowser
            u = (url or "").strip()
            if not u:
                return "Error: URL is empty."
            if not _is_url(u):
                u = "https://" + u if not u.startswith("//") else "https:" + u
            webbrowser.open(u)
            logger.info("Opened URL: %s", u)
            return f"Opened in browser: {u}"
        except Exception as e:
            logger.exception("open_url failed: %s", e)
            return f"Error opening URL: {e}"


def get_files_tools():
    """Return list of file system tool instances."""
    return [ListFilesTool(), OpenFileTool(), OpenUrlTool()]
