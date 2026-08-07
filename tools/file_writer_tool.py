"""
Tool 2: File Writer

Saves markdown notes to the notes/ directory. Kept deliberately dumb and
side-effect-only (no LLM calls in here) so it's easy to test in isolation.
"""
import os
import re
from datetime import datetime

NOTES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "notes"
)


def _slugify(text: str) -> str:
    text = re.sub(r"[^a-zA-Z0-9\s-]", "", text).strip().lower()
    return re.sub(r"[\s-]+", "-", text)[:60] or "note"


def write_note(title: str, content: str) -> str:
    """Write content to a markdown file in the notes directory."""
    os.makedirs(NOTES_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"{timestamp}-{_slugify(title)}.md"
    filepath = os.path.join(NOTES_DIR, filename)
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"# {title}\n\n")
            f.write(f"_Saved: {datetime.now().isoformat()}_\n\n")
            f.write(content)
        return f"Note saved to {filepath}"
    except Exception as e:
        return f"File write error: {e}"


TOOL_SCHEMA = {
    "name": "write_note",
    "description": "Save content as a markdown note file to disk.",
    "input_schema": {
        "type": "object",
        "properties": {
            "title": {
                "type": "string",
                "description": "Title of the note, used to build the filename",
            },
            "content": {
                "type": "string",
                "description": "The markdown content to save",
            },
        },
        "required": ["title", "content"],
    },
}
