"""
Reading and writing Sophia's JSON data files safely.

- write_json saves atomically: the data goes to a temporary file in the
  same folder, which then replaces the old file in one step. A crash or
  power cut mid-save leaves the previous version, never half a file.
- read_json never stops Sophia from starting: a damaged file is moved
  aside as NAME.corrupt-DATE.json (so nothing is lost and it can be
  inspected) and the default is used instead.
"""

import json
import logging
import os
import tempfile
import time
from pathlib import Path
from typing import Any

log = logging.getLogger("sophia.storage")


def read_json(path: str | Path, default: Any) -> Any:
    """
    The file's data; `default` if it is missing, empty or damaged. If the
    data is not the same kind as `default` (a list where a dict belongs)
    the file is treated as damaged too.
    """

    path = Path(path)

    try:
        text = path.read_text(encoding="utf-8")

    except FileNotFoundError:
        return default

    except OSError as e:

        log.warning("Could not read %s: %s", path.name, e)

        return default

    if not text.strip():
        return default

    try:

        data = json.loads(text)

        if default is not None and not isinstance(data, type(default)):
            raise ValueError(f"expected {type(default).__name__}, found {type(data).__name__}")

        return data

    except ValueError as e:

        backup: Path | None = path.with_name(
            f"{path.stem}.corrupt-{time.strftime('%Y%m%d-%H%M%S')}{path.suffix}"
        )

        try:
            path.replace(backup)  # type: ignore[arg-type]

        except OSError:
            backup = None

        log.warning(
            "%s was damaged (%s); %s, starting with empty data",
            path.name, e, f"kept it as {backup.name}" if backup else "could not move it aside",
        )

        return default


def write_json(path: str | Path, data: Any, **dump_options: Any) -> None:
    """
    Save atomically (see the module docstring). dump_options go to json.dump.
    """

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    dump_options.setdefault("indent", 2)
    dump_options.setdefault("ensure_ascii", False)

    handle, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)

    try:

        with os.fdopen(handle, "w", encoding="utf-8") as f:

            json.dump(data, f, **dump_options)

            f.flush()
            os.fsync(f.fileno())

        os.replace(temporary, path)

    except BaseException:

        try:
            os.unlink(temporary)

        except OSError:
            pass

        raise
