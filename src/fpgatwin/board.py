"""Board definition loader (``boards/<id>/board.yaml``)."""

from __future__ import annotations

from importlib import resources
from typing import Any

import yaml

_BOARDS_PKG = "fpgatwin.boards"


def list_boards() -> list[str]:
    """Return the ids of all bundled boards, sorted."""
    root = resources.files(_BOARDS_PKG)
    return sorted(
        entry.name
        for entry in root.iterdir()
        if entry.is_dir() and entry.joinpath("board.yaml").is_file()
    )


def load_board(board_id: str) -> dict[str, Any]:
    """Load and return the parsed ``board.yaml`` for *board_id*.

    Raises ``KeyError`` if the board is not bundled.
    """
    path = resources.files(_BOARDS_PKG).joinpath(board_id, "board.yaml")
    if not path.is_file():
        raise KeyError(f"unknown board '{board_id}' (available: {', '.join(list_boards())})")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if data.get("board", {}).get("id") != board_id:
        raise ValueError(f"{board_id}/board.yaml: board.id does not match directory name")
    return data


SEGMENTS = ("a", "b", "c", "d", "e", "f", "g", "dp")


def seven_segment_displays(board: dict[str, Any]) -> list[dict[str, Any]]:
    """Normalise every ``seven_segment`` peripheral.

    A display has one or more digits. Digits either share the display's ``segments`` and are
    selected by their own scan pin (multiplexed), or carry their own ``segments`` and no scan
    pin (static, always selected). Returns, per display::

        {id, label, segment_active_high, digit_active_high, scanned,
         digits: [{label, select: pin | None, segments: {a..dp: pin | None}}]}
    """
    out = []
    for per in board.get("peripherals", []):
        if per["type"] != "seven_segment":
            continue
        shared = per.get("segments", {})
        digits = []
        for i, d in enumerate(per.get("digits", [])):
            segs = d.get("segments", shared)
            unknown = set(segs) - set(SEGMENTS)
            if unknown:
                raise ValueError(f"{per['id']}: unknown segment(s) {sorted(unknown)}")
            digits.append({"label": d.get("label", f"{per['id']}.{i}"), "select": d.get("pin"),
                           "segments": {s: segs.get(s) for s in SEGMENTS}})
        scanned = any(d["select"] for d in digits)
        if scanned and not all(d["select"] for d in digits):
            raise ValueError(f"{per['id']}: either every digit has a scan pin or none does")
        if scanned and any("segments" in d for d in per.get("digits", [])):
            raise ValueError(f"{per['id']}: scanned digits share the display's segments")
        out.append({"id": per["id"], "label": per.get("label", per["id"]),
                    "segment_active_high": per.get("segment_active_high", True),
                    "digit_active_high": per.get("digit_active_high", True),
                    "scanned": scanned, "digits": digits})
    return out


def pin_map(board: dict[str, Any]) -> dict[str, str]:
    """Return a flat ``{physical_pin: label}`` map of every pin the board defines."""
    pins: dict[str, str] = {}

    def add(pin: str, label: str) -> None:
        if pin in pins:
            raise ValueError(f"pin {pin} defined twice: '{pins[pin]}' and '{label}'")
        pins[pin] = label

    for clk in board.get("clocks", []):
        for role, pin in clk["pins"].items():
            add(pin, f"{clk['name']}.{role}")
    for per in board.get("peripherals", []):
        for item in per.get("items", []):
            add(item["pin"], item["label"])
        for role, pin in per.get("pins", {}).items():
            add(pin, f"{per['id']}.{role}")
    for disp in seven_segment_displays(board):
        for pin, label in seven_segment_pins(disp).items():
            add(pin, label)
    return pins


def seven_segment_pins(disp: dict[str, Any]) -> dict[str, str]:
    """``{pin: label}`` for one normalised display (shared segment pins listed once)."""
    pins: dict[str, str] = {}
    for d in disp["digits"]:
        if d["select"]:
            pins[d["select"]] = f"{disp['id']}.{d['label']}"
        for seg, pin in d["segments"].items():
            if pin and pin not in pins:
                prefix = disp["id"] if disp["scanned"] else f"{disp['id']}.{d['label']}"
                pins[pin] = f"{prefix}.{seg}"
    return pins
