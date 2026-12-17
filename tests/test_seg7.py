"""7-segment displays: board.yaml model, pin mapping and the harness duty-cycle tracker."""

from pathlib import Path

import pytest

from fpgatwin.board import load_board, pin_map, seven_segment_displays
from fpgatwin.constraints.ucf import parse_ucf_text
from fpgatwin.rtl.mapping import build_mapping
from fpgatwin.rtl.ports import Port
from fpgatwin.rtl.toolchain import ToolchainError, find_toolchain

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sp601_seg7"
PS = 10**12
SCAN_PERIOD_PS = 4 * 2**15 * PS // 27_000_000  # the example's full scan of 4 digits
# a b c d e f g (dp separate) -> hex digit, for decoding what the display shows
GLYPHS = {"1111110": 0, "0110000": 1, "1101101": 2, "1111001": 3, "0110011": 4, "1011011": 5,
          "1011111": 6, "1110000": 7, "1111111": 8, "1111011": 9, "1110111": 10, "0011111": 11,
          "1001110": 12, "0111101": 13, "1001111": 14, "1000111": 15}


def board():
    return load_board("xilinx_sp601")


def test_board_defines_both_displays():
    scan, static = seven_segment_displays(board())
    assert scan["id"] == "seg7_scan" and scan["scanned"]
    assert [d["select"] for d in scan["digits"]] == ["V4", "T4", "P7", "N6"]
    assert all(d["segments"]["a"] == "V15" and d["segments"]["dp"] == "U8" for d in scan["digits"])
    assert not static["scanned"] and [d["select"] for d in static["digits"]] == [None] * 4
    assert static["digits"][3]["segments"]["dp"] == "D9"
    assert not scan["segment_active_high"] and not scan["digit_active_high"]
    pins = pin_map(board())  # raises on any pin defined twice
    seg_pins = [p for p, label in pins.items() if label.startswith("seg7_")]
    assert len(seg_pins) == 8 + 4 + 4 * 8


@pytest.mark.parametrize("digits, message", [
    ([{"label": "A", "pin": "X1"}, {"label": "B"}], "either every digit"),
    ([{"label": "A", "segments": {"a": "X1", "h": "X2"}}], "unknown segment"),
])
def test_bad_display_definitions(digits, message):
    b = {"peripherals": [{"id": "d", "type": "seven_segment", "segments": {"a": "X9"},
                          "digits": digits}]}
    with pytest.raises(ValueError, match=message):
        seven_segment_displays(b)


def test_mapping_connects_segments_and_scan_lines():
    ports = [Port("SEG", "out", 7, 0, False), Port("DIG", "out", 3, 0, False),
             Port("HEX1", "out", 7, 0, False), Port("bad", "in", 0, 0, False)]
    ucf = "".join(f'NET "SEG<{i}>" LOC={p};' for i, p in
                  enumerate(["V15", "U15", "V12", "T12", "V11", "U11", "V8", "U8"]))
    ucf += "".join(f'NET "DIG<{i}>" LOC={p};' for i, p in enumerate(["V4", "T4", "P7", "N6"]))
    ucf += 'NET "HEX1<0>" LOC=A15; NET "HEX1<7>" LOC=M8; NET "bad" LOC=F9;'
    mp = build_mapping(board(), ports, parse_ucf_text(ucf))
    scan, static = mp.seg7
    assert scan.id == "seg7_scan" and scan.sel == [(1, 0), (1, 1), (1, 2), (1, 3)]
    assert all(digit == [(0, i) for i in range(8)] for digit in scan.segs)  # shared segments
    assert static.id == "seg7_static" and static.sel == [None] * 4
    assert static.segs[1][0] == (2, 0) and static.segs[1][7] == (2, 7)
    assert static.segs[1][1] is None and static.segs[0] == [None] * 8
    assert {"V15", "N6", "A15", "M8"} <= set(mp.connected_pins)
    assert any("F9" in w and "not simulated" in w for w in mp.warnings)  # input on a segment pin


# ---- integration --------------------------------------------------------------------

try:
    TOOLCHAIN = find_toolchain()
except ToolchainError as exc:  # pragma: no cover - depends on the machine
    TOOLCHAIN, REASON = None, str(exc)
else:
    REASON = ""

needs_toolchain = pytest.mark.skipif(TOOLCHAIN is None, reason=f"toolchain missing: {REASON}")


@pytest.fixture(scope="module")
def built():
    from fpgatwin.rtl.build import build

    return build(board(), sorted(EXAMPLE.glob("*.v")), EXAMPLE / "seg7_demo.ucf",
                 toolchain=TOOLCHAIN)


@pytest.fixture
def engine(built):
    from fpgatwin.rtl.engine import VerilatorEngine

    eng = VerilatorEngine(board(), built, echo_console=False)
    assert eng.status == "running", eng.message
    yield eng
    eng.close()


def decode(levels):
    """[[a..dp] per digit] -> ([digit values], [dp lit])"""
    values, dps = [], []
    for segs in levels:
        key = "".join("1" if v > 0.5 else "0" for v in segs[:7])
        values.append(GLYPHS.get(key))
        dps.append(segs[7] > 0.5)
    return values, dps


@needs_toolchain
def test_both_displays_show_the_count(engine):
    assert [d["id"] for d in engine.info["seg7"]] == ["seg7_scan", "seg7_static"]
    engine.advance_ps(PS // 4 + PS // 100)  # 2.5 ticks of 0.1 s -> n = 2
    engine.set_pin("D14", 1)  # SW8.1 pauses the count
    engine.advance_ps(PS // 100)
    engine.advance_ps(2 * SCAN_PERIOD_PS)  # report over whole scans: each digit lit 1/4
    snap = engine.snapshot()
    scan_vals, scan_dp = decode(snap["seg7"]["seg7_scan"])
    hex_vals, hex_dp = decode(snap["seg7"]["seg7_static"])
    assert scan_vals == [0, 0, 0, 2] and scan_dp == [False, False, True, False]  # "000.2"
    assert hex_vals == [0, 0, 0, 2] and hex_dp == [False] * 4
    lit = [v for d in snap["seg7"]["seg7_scan"] for v in d if v > 0]
    assert min(lit) >= 0.9  # a 1/4 duty is shown as full brightness
    leds = [snap["pins"][p] for p in ("E13", "C14", "C4", "A4")]
    assert leds == [0, 1, 0, 0]


@needs_toolchain
def test_scanned_digits_blend_within_a_partial_scan(engine):
    engine.advance_ps(SCAN_PERIOD_PS // 4)  # only DIG0 was selected during this window
    digits = engine.snapshot()["seg7"]["seg7_scan"]
    assert decode(digits)[0][0] == 0  # DIG0 shows "0" at full level
    assert all(v == 0 for d in digits[1:] for v in d)  # the others were never selected


@needs_toolchain
def test_reset_clears_both_displays(engine):
    engine.advance_ps(PS // 2)
    engine.set_pin("N4", 1)
    engine.advance_ps(PS // 1000)
    engine.set_pin("D14", 1)
    engine.set_pin("N4", 0)
    engine.advance_ps(2 * SCAN_PERIOD_PS)
    snap = engine.snapshot()["seg7"]
    assert decode(snap["seg7_scan"])[0] == [0, 0, 0, 0]
    assert decode(snap["seg7_static"])[0] == [0, 0, 0, 0]
