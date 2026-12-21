"""FastAPI stack metadata and shared manifest detection."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

from .base import StackExtractor
from .python import CONVENTIONS_FILES, CONVENTIONS_PROMPT

_DEPENDENCY = re.compile(r"^fastapi(?=\s|\[|[<>=!~;@#]|$)", re.IGNORECASE)


def _is_fastapi(requirement: object) -> bool:
    return isinstance(requirement, str) and bool(_DEPENDENCY.match(requirement.strip()))


def has_fastapi_dependency(root: str | Path = ".") -> bool:
    root = Path(root)
    try:
        requirements = (root / "requirements.txt").read_text(encoding="utf-8")
        if any(_is_fastapi(line) for line in requirements.splitlines()):
            return True
    except (OSError, UnicodeError):
        pass

    try:
        with (root / "pyproject.toml").open("rb") as manifest:
            data = tomllib.load(manifest)
    except (OSError, ValueError):
        return False

    project = data.get("project")
    dependencies = project.get("dependencies") if isinstance(project, dict) else None
    if isinstance(dependencies, list) and any(_is_fastapi(dep) for dep in dependencies):
        return True
    tool = data.get("tool")
    poetry = tool.get("poetry") if isinstance(tool, dict) else None
    poetry_deps = poetry.get("dependencies") if isinstance(poetry, dict) else None
    return isinstance(poetry_deps, dict) and any(key.lower() == "fastapi" for key in poetry_deps)


EXTRACTOR = StackExtractor(
    name="fastapi",
    graph_prompt=(
        "Summarize this FastAPI module in 2–3 sentences. Identify observed path operations "
        "and router prefixes, Pydantic request/response models, and dependencies declared "
        "with Depends or Security. Do not infer routes or wiring that are not shown."
    ),
    conventions_prompt=(
        CONVENTIONS_PROMPT
        + "\nFor ESTRUCTURA, note FastAPI path operations, APIRouter and include_router wiring, "
        "Pydantic schemas, and Depends/Security usage where visible. "
        "For MANEJO_ERRORES, include HTTPException or exception handlers only when observed."
    ),
    conventions_files=list(CONVENTIONS_FILES),
)
