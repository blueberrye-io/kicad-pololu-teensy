#!/usr/bin/env python3
"""Generate the KiCad symbol and footprint library of this repository.

Run from the repository root:  python3 tools/gen_lib.py

Writes
  symbols/Pololu_Teensy.kicad_sym
  footprints/Pololu_Teensy.pretty/*.kicad_mod

All dimensions come from the manufacturers' drawings, listed per part below.
Coordinates are in mm, top view (component side up), KiCad convention:
x to the right, y downwards, pin 1 at the footprint origin.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = "Pololu_Teensy"
GEN = '(generator "kicad-pololu-teensy") (generator_version "1.0")'

# ── helpers ──────────────────────────────────────────────────────────


def f(v: float) -> str:
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def font(size=1.27):
    return f"(effects (font (size {f(size)} {f(size)})))"


def prop(name, value, x, y, hide=False, justify=None):
    j = f" (justify {justify})" if justify else ""
    h = " (hide yes)" if hide else ""
    return (f'    (property "{name}" "{value}" (at {f(x)} {f(y)} 0)'
            f" (effects (font (size 1.27 1.27)){j}{h}))")


# ── symbols ──────────────────────────────────────────────────────────


class Sym:
    """Rectangle symbol. Pins: (number, name, etype, side, slot, hidden)."""

    def __init__(self, name, ref, value, fp, ds, desc, keys, width, pins,
                 top_slots, bottom_slots, left_slots, right_slots):
        self.__dict__.update(locals())

    def render(self) -> str:
        p = 2.54
        w = self.width
        top_off = 2 if self.top_slots else 0     # keep side pin names clear of top pins
        bot_off = 2 if self.bottom_slots else 0  # ... and of the bottom pins
        rows = max(self.left_slots, self.right_slots) + top_off + bot_off
        # body: top edge at y_top, rows of left/right pins below
        h_top = p * (rows + 1)
        y_top = h_top / 2
        y_top = round(y_top / p) * p
        y_bot = y_top - h_top
        half = w / 2
        out = [f'  (symbol "{self.name}" (pin_names (offset 1.016)) (exclude_from_sim no)'
               f" (in_bom yes) (on_board yes)"]
        out.append(prop("Reference", self.ref, -half, y_top + 1.27, justify="left"))
        out.append(prop("Value", self.value, -half, y_bot - 1.27 - (p if self.bottom_slots else 0),
                        justify="left"))
        out.append(prop("Footprint", f"{LIB}:{self.fp}", 0, y_bot - 5.08, hide=True))
        out.append(prop("Datasheet", self.ds, 0, y_bot - 7.62, hide=True))
        out.append(prop("Description", self.desc, 0, y_bot - 10.16, hide=True))
        out.append(prop("ki_keywords", self.keys, 0, 0, hide=True))
        out.append(prop("ki_fp_filters", f"{self.fp}*", 0, 0, hide=True))
        out.append(f'    (symbol "{self.name}_0_1"')
        out.append(f"      (rectangle (start {f(-half)} {f(y_top)}) (end {f(half)} {f(y_bot)})"
                   " (stroke (width 0.254) (type default)) (fill (type background)))")
        out.append("    )")
        out.append(f'    (symbol "{self.name}_1_1"')
        L = 2.54
        for num, name, et, side, slot, hidden in self.pins:
            if side == "L":
                x, y, a = -half - L, y_top - p * (slot + 1 + top_off), 0
            elif side == "R":
                x, y, a = half + L, y_top - p * (slot + 1 + top_off), 180
            elif side == "T":
                x, y, a = (slot - (self.top_slots - 1) / 2) * p, y_top + L, 270
            else:
                x, y, a = (slot - (self.bottom_slots - 1) / 2) * p, y_bot - L, 90
            hid = " hide" if hidden else ""
            out.append(f"      (pin {et} line (at {f(x)} {f(y)} {a}) (length {f(L)}){hid}"
                       f' (name "{name}" {font()}) (number "{num}" {font()}))')
        out.append("    )")
        out.append("  )")
        return "\n".join(out)


def teensy_symbol() -> Sym:
    # Pin numbers follow the footprint (see teensy_footprint).
    # bottom row (top view, USB left), left to right: pads 1..24
    bottom = ["GND"] + [str(i) for i in range(13)] + ["3.3V"] + [str(i) for i in range(24, 33)]
    # top row, left to right: VIN GND 3.3V 23..13 GND 41..33 -> pads 48..25
    top = ["VIN", "GND", "3.3V"] + [str(i) for i in range(23, 12, -1)] + ["GND"] + \
          [str(i) for i in range(41, 32, -1)]
    num_of = {}
    for i, n in enumerate(bottom):
        num_of.setdefault(n, []).append(str(i + 1))
    for j, n in enumerate(top):
        num_of.setdefault(n, []).append(str(48 - j))
    inner = {"VBAT": "49", "3.3V": "50", "GND": "51", "PROGRAM": "52", "ON/OFF": "53"}
    for n, k in inner.items():
        num_of.setdefault(n, []).append(k)

    alt = {  # main alternate functions, from the PJRC pin card (rev 4)
        0: "RX1/CS1", 1: "TX1/MISO1", 7: "RX2", 8: "TX2", 10: "CS", 11: "MOSI", 12: "MISO",
        13: "SCK/LED", 14: "A0/TX3", 15: "A1/RX3", 16: "A2/RX4/SCL1", 17: "A3/TX4/SDA1",
        18: "A4/SDA", 19: "A5/SCL", 20: "A6/TX5", 21: "A7/RX5", 22: "A8", 23: "A9",
        24: "A10/TX6/SCL2", 25: "A11/RX6/SDA2", 26: "A12/MOSI1", 27: "A13/SCK1",
        28: "RX7", 29: "TX7", 34: "RX8", 35: "TX8", 36: "CS", 37: "CS",
        38: "A14/CS1", 39: "A15/MISO1", 40: "A16", 41: "A17",
    }
    pins = []
    # left: supply and control, then D0..D20; right: D21..D41; bottom: GND
    left = [("VIN", "power_in"), ("3.3V", "power_out"), ("VBAT", "power_in"),
            ("ON/OFF", "input"), ("PROGRAM", "input")]
    slot = 0
    for n, et in left:
        nums = num_of[n]
        pins.append((nums[0], n, et, "L", slot, False))
        for extra in nums[1:]:
            pins.append((extra, n, "passive", "L", slot, True))
        slot += 1
    slot += 1
    for d in range(21):
        pins.append((num_of[str(d)][0], f"{d}/{alt[d]}" if d in alt else str(d),
                     "bidirectional", "L", slot, False))
        slot += 1
    left_slots = slot
    for k, d in enumerate(range(21, 42)):
        pins.append((num_of[str(d)][0], f"{d}/{alt[d]}" if d in alt else str(d),
                     "bidirectional", "R", k + 6, False))
    gnd = num_of["GND"]
    pins.append((gnd[0], "GND", "power_in", "B", 0, False))
    for extra in gnd[1:]:
        pins.append((extra, "GND", "passive", "B", 0, True))
    return Sym("Teensy_4.1", "U", "Teensy_4.1", "Teensy_4.1",
               "https://www.pjrc.com/store/teensy41.html",
               "Teensy 4.1 (PJRC), i.MX RT1062 600 MHz, 3.3 V I/O (not 5 V tolerant), "
               "48 outer pins and 5-pin VBAT/ON-OFF column",
               "Teensy 4.1 PJRC iMXRT1062 microcontroller module", 35.56,
               pins, 0, 1, left_slots, 21 + 6)


def vl6180x_symbol() -> Sym:
    pins = [
        ("2", "VIN", "power_in", "T", 0, False),
        ("1", "VDD", "power_out", "T", 2, False),
        ("3", "GND", "power_in", "B", 0, False),
        ("4", "SDA", "bidirectional", "L", 0, False),
        ("5", "SCL", "input", "L", 1, False),
        ("6", "GPIO0/CE", "input", "L", 2, False),
        ("7", "GPIO1", "open_collector", "L", 3, False),
    ]
    return Sym("Pololu_VL6180X_Carrier", "U", "Pololu_2489_VL6180X",
               "Pololu_VL6180X_Carrier", "https://www.pololu.com/product/2489",
               "Pololu #2489 VL6180X time-of-flight distance sensor carrier with 2.8 V regulator. "
               "VIN 2.8-5.5 V; SDA/SCL level-shifted to VIN; GPIO0/GPIO1 at VDD (2.8 V) level, "
               "not 5 V tolerant; VDD = regulated 2.8 V output. I2C address 0x29.",
               "Pololu VL6180X ToF distance sensor I2C carrier", 15.24, pins, 3, 1, 4, 0)


def d24v5_symbol() -> Sym:
    pins = [
        ("2", "VIN", "power_in", "L", 0, False),
        ("1", "~{SHDN}", "input", "L", 2, False),
        ("4", "VOUT", "power_out", "R", 0, False),
        ("3", "GND", "power_in", "B", 0, False),
    ]
    return Sym("Pololu_D24V5F3", "U", "Pololu_2842_D24V5F3", "Pololu_D24V5Fx",
               "https://www.pololu.com/product/2842",
               "Pololu #2842 D24V5F3 step-down regulator, 3.3 V 500 mA, VIN 3.4-36 V. "
               "SHDN active low with 100 k pull-up to VIN (leave open to enable). "
               "The footprint fits the whole D24V5Fx family (#2840-#2847).",
               "Pololu D24V5F3 step-down buck regulator 3.3V module", 15.24, pins, 0, 1, 3, 3)


def encoder_symbol() -> Sym:
    pins = [
        ("1", "M1", "passive", "R", 0, False),
        ("2", "M2", "passive", "R", 1, False),
        ("3", "VCC", "power_in", "T", 0, False),
        ("4", "OUTA", "open_collector", "L", 0, False),
        ("5", "OUTB", "open_collector", "L", 1, False),
        ("6", "GND", "power_in", "B", 0, False),
    ]
    return Sym("Pololu_MMG_Encoder_12CPR", "U", "Pololu_2598_Encoder",
               "Pololu_MMG_Encoder_enc03a", "https://www.pololu.com/product/2598",
               "Pololu magnetic encoder for micro metal gearmotors, 12 CPR, VCC 2.7-18 V, "
               "outputs A/B pulled up to VCC by 10 k on the encoder board. "
               "Old version #2598 (board enc03a) does NOT fit HPCB motors. "
               "M1/M2 are the motor terminals.",
               "Pololu encoder quadrature micro metal gearmotor hall", 15.24, pins, 1, 1, 2, 2)


def vl53l0x_symbol() -> Sym:
    pins = [
        ("2", "VIN", "power_in", "T", 0, False),
        ("1", "VDD", "power_out", "T", 2, False),
        ("3", "GND", "power_in", "B", 0, False),
        ("4", "SDA", "bidirectional", "L", 0, False),
        ("5", "SCL", "input", "L", 1, False),
        ("6", "~{XSHUT}", "input", "L", 2, False),
        ("7", "GPIO1", "open_collector", "L", 3, False),
    ]
    return Sym("Pololu_VL53L0X_Carrier", "U", "Pololu_2490_VL53L0X",
               "Pololu_ToF_Carrier_irs11a", "https://www.pololu.com/product/2490",
               "Pololu #2490 VL53L0X time-of-flight distance sensor carrier (up to 2 m) with "
               "2.8 V regulator. VIN 2.6-5.5 V; SDA/SCL level-shifted to VIN; XSHUT (active "
               "low, pulled up to VDD) and GPIO1 at VDD level, not 5 V tolerant. I2C address "
               "0x29. Same board (irs11a) as the VL53L1X, VL53L3CX and VL53L4CD carriers.",
               "Pololu VL53L0X ToF distance sensor I2C carrier", 15.24, pins, 3, 1, 4, 0)


def s7v8_symbol(name, value, url, vout_text) -> Sym:
    pins = [
        ("2", "VIN", "power_in", "L", 0, False),
        ("1", "~{SHDN}", "input", "L", 2, False),
        ("4", "VOUT", "power_out", "R", 0, False),
        ("3", "GND", "power_in", "B", 0, False),
    ]
    return Sym(name, "U", value, "Pololu_S7V8x", url,
               f"Pololu {value.replace('_', ' ')} step-up/step-down regulator, {vout_text}, "
               "VIN 2.7-11.8 V, typically 0.5-1 A. SHDN active low with 100 k pull-up to VIN "
               "(leave open to enable).",
               "Pololu S7V8 regulator buck boost module", 15.24, pins, 0, 1, 3, 3)


def u1v10f5_symbol() -> Sym:
    pins = [
        ("1", "VIN", "power_in", "L", 0, False),
        ("3", "VOUT", "power_out", "R", 0, False),
        ("2", "GND", "power_in", "B", 0, False),
    ]
    return Sym("Pololu_U1V10F5", "U", "Pololu_2564_U1V10F5", "Pololu_U1V10Fx",
               "https://www.pololu.com/product/2564",
               "Pololu #2564 U1V10F5 step-up regulator, 5 V fixed output, VIN 0.5-5.5 V "
               "(runs down to 0.3 V once started), input current up to about 1.2 A. "
               "No shutdown pin. The footprint also fits the U1V10F3 (#2563).",
               "Pololu U1V10F5 boost regulator 5V module", 15.24, pins, 0, 1, 1, 1)


def max14870_symbol() -> Sym:
    pins = [
        ("7", "VIN", "power_in", "T", 0, False),
        ("10", "VM", "passive", "T", 2, False),
        ("1", "PWM", "input", "L", 0, False),
        ("2", "DIR", "input", "L", 1, False),
        ("4", "~{EN}", "input", "L", 2, False),
        ("3", "~{FLT}", "open_collector", "L", 3, False),
        ("9", "M1", "output", "R", 0, False),
        ("8", "M2", "output", "R", 1, False),
        ("5", "GND", "power_in", "B", 0, False),
        ("6", "GND", "passive", "B", 0, True),
    ]
    return Sym("Pololu_MAX14870_Carrier", "U", "Pololu_2961_MAX14870",
               "Pololu_MAX14870_Carrier", "https://www.pololu.com/product/2961",
               "Pololu #2961 MAX14870 single brushed DC motor driver carrier, VIN 4.5-36 V "
               "(reverse protected; VM = supply after the protection), 1.7 A continuous, 2.5 A "
               "peak. PWM and EN pulled low (100 k), EN active low; FLT open drain, needs an "
               "external pull-up. Logic 3 V and 5 V compatible, no logic supply needed.",
               "Pololu MAX14870 motor driver H-bridge carrier", 20.32, pins, 3, 1, 4, 2)


def drv8801_symbol() -> Sym:
    pins = [
        ("10", "VMM", "power_in", "T", 0, False),
        ("1", "VDD", "power_in", "T", 2, False),
        ("5", "PWM", "input", "L", 0, False),
        ("4", "DIR", "input", "L", 1, False),
        ("2", "BRK", "input", "L", 2, False),
        ("3", "~{SLP}", "input", "L", 3, False),
        ("12", "~{FLT}", "open_collector", "L", 4, False),
        ("8", "OUT+", "output", "R", 0, False),
        ("9", "OUT-", "output", "R", 1, False),
        ("11", "CS", "output", "R", 3, False),
        ("6", "GND", "power_in", "B", 0, False),
        ("7", "GND", "passive", "B", 0, True),
    ]
    return Sym("Pololu_DRV8801_Carrier", "U", "Pololu_2136_DRV8801",
               "Pololu_DRV8801_Carrier", "https://www.pololu.com/product/2136",
               "Pololu #2136 DRV8801 single brushed DC motor driver carrier, VMM 8-36 V, 1 A "
               "continuous, 2.8 A peak. VDD 3.3-6.5 V only feeds the on-board pull-ups. PWM "
               "pulled low, BRK and SLP pulled high, DIR undefined (drive it). FLT open drain, "
               "pulled up to VDD. CS about 500 mV/A. Pololu: not recommended for new designs.",
               "Pololu DRV8801 motor driver H-bridge carrier", 20.32, pins, 3, 1, 5, 4)


def write_symbols():
    syms = [teensy_symbol(), vl6180x_symbol(), d24v5_symbol(), encoder_symbol(),
            vl53l0x_symbol(),
            s7v8_symbol("Pololu_S7V8F3", "Pololu_2122_S7V8F3",
                        "https://www.pololu.com/product/2122", "3.3 V fixed output"),
            s7v8_symbol("Pololu_S7V8A", "Pololu_2118_S7V8A",
                        "https://www.pololu.com/product/2118",
                        "output adjustable 2.5-8 V with trimmer"),
            u1v10f5_symbol(), max14870_symbol(), drv8801_symbol()]
    text = f"(kicad_symbol_lib (version 20231120) {GEN}\n"
    text += "\n".join(s.render() for s in syms) + "\n)\n"
    out = ROOT / "symbols" / f"{LIB}.kicad_sym"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(" ", out.relative_to(ROOT))


# ── footprints ───────────────────────────────────────────────────────


class Fp:
    def __init__(self, name, descr, tags, ox, oy):
        self.name, self.descr, self.tags = name, descr, tags
        self.ox, self.oy = ox, oy  # drawing coordinates of pin 1 -> origin
        self.items: list[str] = []

    def P(self, x, y):
        return f"{f(x - self.ox)} {f(y - self.oy)}"

    def line(self, x1, y1, x2, y2, layer, w):
        self.items.append(f"  (fp_line (start {self.P(x1, y1)}) (end {self.P(x2, y2)})"
                          f' (stroke (width {f(w)}) (type solid)) (layer "{layer}"))')

    def rect(self, x1, y1, x2, y2, layer, w):
        self.items.append(f"  (fp_rect (start {self.P(x1, y1)}) (end {self.P(x2, y2)})"
                          f' (stroke (width {f(w)}) (type solid)) (fill none) (layer "{layer}"))')

    def circle(self, cx, cy, r, layer, w):
        self.items.append(f"  (fp_circle (center {self.P(cx, cy)}) (end {self.P(cx + r, cy)})"
                          f' (stroke (width {f(w)}) (type solid)) (fill none) (layer "{layer}"))')

    def arc(self, sx, sy, mx, my, ex, ey, layer, w):
        self.items.append(f"  (fp_arc (start {self.P(sx, sy)}) (mid {self.P(mx, my)})"
                          f" (end {self.P(ex, ey)})"
                          f' (stroke (width {f(w)}) (type solid)) (layer "{layer}"))')

    def text(self, s, x, y, layer, size=1.0):
        self.items.append(f'  (fp_text user "{s}" (at {self.P(x, y)} 0) (layer "{layer}")'
                          f" (effects (font (size {f(size)} {f(size)}) (thickness {f(size * 0.15)}))))")

    def pad(self, num, x, y, drill, size, square=False):
        shape = "rect" if square else "circle"
        self.items.append(f'  (pad "{num}" thru_hole {shape} (at {self.P(x, y)})'
                          f" (size {f(size)} {f(size)}) (drill {f(drill)})"
                          f' (layers "*.Cu" "*.Mask"))')

    def npth(self, x, y, d):
        self.items.append(f'  (pad "" np_thru_hole circle (at {self.P(x, y)})'
                          f' (size {f(d)} {f(d)}) (drill {f(d)}) (layers "*.Cu" "*.Mask"))')

    def outline(self, x1, y1, x2, y2):
        """Fab body, silk outline (0.11 outside), courtyard (0.25 outside, 0.01 grid)."""
        self.rect(x1, y1, x2, y2, "F.Fab", 0.1)
        s = 0.11
        self.rect(x1 - s, y1 - s, x2 + s, y2 + s, "F.SilkS", 0.12)

        def g(v, up):
            import math
            return (math.ceil(v * 100 - 1e-6) if up else math.floor(v * 100 + 1e-6)) / 100
        c = 0.25
        self.rect(g(x1 - c, False), g(y1 - c, False), g(x2 + c, True), g(y2 + c, True),
                  "F.CrtYd", 0.05)

    def render(self, ref_xy, val_xy) -> str:
        head = [f'(footprint "{self.name}" (version 20240108) {GEN} (layer "F.Cu")',
                f'  (descr "{self.descr}")', f'  (tags "{self.tags}")',
                f'  (property "Reference" "REF**" (at {self.P(*ref_xy)} 0) (layer "F.SilkS")'
                " (effects (font (size 1 1) (thickness 0.15))))",
                f'  (property "Value" "{self.name}" (at {self.P(*val_xy)} 0) (layer "F.Fab")'
                " (effects (font (size 1 1) (thickness 0.15))))",
                "  (attr through_hole)"]
        return "\n".join(head + self.items) + "\n)\n"


def teensy_footprint():
    # PJRC dimensions_teensy41.png: board 60.96 x 17.78, rows 15.24 apart,
    # first column 1.27 from the USB edge, 24 pins per row, 2.54 pitch.
    # Inner column (VBAT..ON/OFF) 45.72 right of the first column.
    W, H = 60.96, 17.78
    fp = Fp("Teensy_4.1",
            "Teensy 4.1 (PJRC), 2x24 pins 2.54 mm, rows 15.24 mm apart, plus 5-pin column "
            "VBAT/3.3V/GND/PROGRAM/ON-OFF; USB end left; source PJRC dimension drawing",
            "Teensy 4.1 PJRC module THT", 1.27, H - 1.27)
    fp.outline(0, 0, W, H)
    # USB connector overhang (0.7 mm beyond the board edge) on Fab and courtyard
    fp.rect(-0.7, 4.86, 0, 12.92, "F.Fab", 0.1)
    fp.text("USB", 3.6, H / 2, "F.SilkS", 1.0)
    fp.text("${REFERENCE}", W / 2, H / 2, "F.Fab", 1.0)
    for i in range(24):
        x = 1.27 + 2.54 * i
        fp.pad(str(i + 1), x, H - 1.27, 1.02, 1.6, square=(i == 0))
        fp.pad(str(48 - i), x, 1.27, 1.02, 1.6)
    xc = 1.27 + 45.72
    for k, num in enumerate(["53", "52", "51", "50", "49"]):  # ON/OFF at the top
        fp.pad(num, xc, 1.27 + 2.54 * (k + 1), 1.02, 1.6)
    # courtyard must include the USB overhang: replace the generic one
    fp.items = [it for it in fp.items if '"F.CrtYd"' not in it]
    fp.rect(-0.95, -0.25, W + 0.25, H + 0.25, "F.CrtYd", 0.05)
    return fp, (W / 2, -1.2), (W / 2, H + 1.4)


def vl6180x_footprint():
    # Pololu 0J1191 (irs09a, 9 Aug 2016): board 12.7 x 17.8; 7 pins 1.27 from the
    # left edge (top view), first 1.27 from the top, pitch 2.54, drill 1.02;
    # 2x mounting holes 2.2 at 2.5 from the right/top/bottom edges;
    # sensor centre 7.2 from the left edge, 8.9 from the bottom edge.
    return tof_carrier("Pololu_VL6180X_Carrier",
                       "Pololu #2489 VL6180X carrier (irs09a), 1x7 pins 2.54 mm, board "
                       "12.7x17.8 mm; mounting holes shown on Fab only; source Pololu "
                       "dimension diagram 0J1191",
                       "Pololu VL6180X ToF carrier",
                       ["VDD", "VIN", "GND", "SDA", "SCL", "GPIO0", "GPIO1"], 7.2)


def pin_labels(fp, pins, dx, dy, size=0.6):
    """Pin names on F.Fab next to each pad: pins = [(name, x, y), ...]."""
    for name, x, y in pins:
        fp.text(name, x + dx, y + dy, "F.Fab", size)


def single_row(name, descr, tags, W, H, names, xs, y, sq_first=True):
    """Module with one row of 2.54 mm pins along the bottom edge (top view)."""
    fp = Fp(name, descr, tags, xs[0], y)
    fp.outline(0, 0, W, H)
    for k, x in enumerate(xs):
        fp.pad(str(k + 1), x, y, 1.02, 1.7, square=(k == 0 and sq_first))
    pin_labels(fp, [(n, x, y) for n, x in zip(names, xs)], 0, -1.8)
    fp.text("${REFERENCE}", W / 2, H / 2 - 1.5, "F.Fab", 1.0)
    return fp, (W / 2, -1.2), (W / 2, H + 1.2)


# Pin order of the Pololu boards: the labels are on the back. Pololu's isometric
# view of the back side shows the label sequence along the pin row; turned so that
# the row lies at the bottom with the board above it (as in the 2D bottom view),
# then mirrored left-right, it gives the top view used here.


def d24v5_footprint():
    # Pololu reg16a drawing (24 Apr 2018, #2840-2847): board 10.2 x 12.7; 4 pins
    # along the bottom edge, 1.27 from it, pitch 2.54, drill 1.02; in the bottom
    # view the leftmost pin is 1.27 from the left edge. Top view, left to right:
    # SHDN, VIN, GND, VOUT (VOUT next to the inductor). Corrected 2026-12-17.
    W, H = 10.2, 12.7
    xs = [W - 1.27 - 2.54 * (3 - k) for k in range(4)]
    return single_row("Pololu_D24V5Fx",
                      "Pololu D24V5Fx step-down regulator (#2840-#2847, reg16a), 1x4 pins "
                      "2.54 mm, top view left to right SHDN VIN GND VOUT, board 10.2x12.7 mm; "
                      "source Pololu dimension diagram",
                      "Pololu D24V5F3 D24V5F5 regulator", W, H,
                      ["SHDN", "VIN", "GND", "VOUT"], xs, H - 1.27)


def s7v8_footprint():
    # Pololu reg09b drawing (13 Oct 2017, #2118 #2122 #2123): board 11.4 x 16.5;
    # 4 pins along the bottom edge, 1.27 from it, pitch 2.54, drill 1.02; in the
    # bottom view the leftmost pin is 1.91 from the left edge. Back-side labels:
    # VOUT GND VIN SHDN -> top view left to right VOUT, GND, VIN, SHDN.
    W, H = 11.4, 16.5
    x0 = W - 1.91 - 3 * 2.54          # leftmost pin in the top view
    xs = [x0 + 2.54 * (3 - k) for k in range(4)]   # pad 1 = SHDN at the right
    return single_row("Pololu_S7V8x",
                      "Pololu S7V8x step-up/step-down regulator (#2118 S7V8A, #2122 S7V8F3, "
                      "#2123 S7V8F5; reg09b), 1x4 pins 2.54 mm, top view left to right "
                      "VOUT GND VIN SHDN, board 11.4x16.5 mm; source Pololu dimension diagram",
                      "Pololu S7V8F3 S7V8F5 S7V8A regulator buck boost", W, H,
                      ["SHDN", "VIN", "GND", "VOUT"], xs, H - 1.27)


def u1v10_footprint():
    # Pololu reg12b drawing (16 Mar 2018, #2563 #2564): board 8.9 x 11.4; 3 pins
    # along the bottom edge, 1.27 from it, pitch 2.54, drill 1.02, outer pins 1.91
    # from the side edges. Back-side labels VIN GND VOUT -> top view left to right
    # VIN, GND, VOUT.
    W, H = 8.9, 11.4
    xs = [1.91 + 2.54 * k for k in range(3)]
    return single_row("Pololu_U1V10Fx",
                      "Pololu U1V10Fx step-up regulator (#2563 U1V10F3, #2564 U1V10F5; reg12b), "
                      "1x3 pins 2.54 mm, top view left to right VIN GND VOUT, board 8.9x11.4 mm; "
                      "source Pololu dimension diagram",
                      "Pololu U1V10F3 U1V10F5 boost regulator", W, H,
                      ["VIN", "GND", "VOUT"], xs, H - 1.27)


def vl53_footprint():
    # Pololu 0J1194 (irs11a, 30 Jul 2024, #2490 #3415 #3416 #3692): same hole
    # pattern as irs09a; sensor centre 6.9 from the left edge, 8.9 from the bottom.
    fp, ref, val = tof_carrier("Pololu_ToF_Carrier_irs11a",
                               "Pololu VL53L0X/VL53L1X/VL53L3CX/VL53L4CD carrier (irs11a; "
                               "#2490 #3415 #3416 #3692), 1x7 pins 2.54 mm, board 12.7x17.8 mm; "
                               "mounting holes on Fab only; source Pololu dimension diagram 0J1194",
                               "Pololu VL53L0X VL53L1X VL53L4CD ToF carrier",
                               ["VDD", "VIN", "GND", "SDA", "SCL", "XSHUT", "GPIO1"], 6.9)
    return fp, ref, val


def tof_carrier(name, descr, tags, names, sensor_x):
    W, H = 12.7, 17.8
    fp = Fp(name, descr, tags, 1.27, 1.27)
    fp.outline(0, 0, W, H)
    for k in range(7):
        fp.pad(str(k + 1), 1.27, 1.27 + 2.54 * k, 1.02, 1.7, square=(k == 0))
    pin_labels(fp, [(n, 1.27, 1.27 + 2.54 * k) for k, n in enumerate(names)], 2.6, 0)
    for y in (2.5, H - 2.5):
        fp.circle(W - 2.5, y, 1.1, "F.Fab", 0.1)
    fp.circle(sensor_x, H - 8.9, 0.8, "F.Fab", 0.1)
    fp.text("ToF", sensor_x, H - 8.9 + 2.0, "F.Fab", 0.8)
    fp.text("${REFERENCE}", W / 2 + 1, H - 1.5, "F.Fab", 1.0)
    return fp, (W / 2, -1.2), (W / 2, H + 1.2)


def two_row(name, descr, tags, W, H, left, right):
    """Carrier with two columns of 2.54 mm pins, 1.27 from the left/right edges.

    left/right: names top to bottom (top view). Numbering DIP-like: left column
    1..n from the top, right column continues from the bottom up.
    """
    n = len(left)
    fp = Fp(name, descr, tags, 1.27, 1.27)
    fp.outline(0, 0, W, H)
    xl, xr = 1.27, W - 1.27
    for k in range(n):
        y = 1.27 + 2.54 * k
        fp.pad(str(k + 1), xl, y, 1.02, 1.7, square=(k == 0))
        fp.pad(str(2 * n - k), xr, y, 1.02, 1.7)
    pin_labels(fp, [(nm, xl, 1.27 + 2.54 * k) for k, nm in enumerate(left)], 2.4, 0)
    pin_labels(fp, [(nm, xr, 1.27 + 2.54 * k) for k, nm in enumerate(right)], -2.4, 0)
    fp.text("${REFERENCE}", W / 2, H / 2, "F.Fab", 1.0)
    return fp, (W / 2, -1.2), (W / 2, H + 1.2)


def max14870_footprint():
    # Pololu md30a drawing (31 Jul 2017, #2961): board 15.24 (drawn 15.2) x 12.7;
    # two columns of 5 pins, 12.70 apart, 1.27 from the side edges, pitch 2.54,
    # drill 1.02. Back-side labels give, in the top view: left column PWM DIR FLT
    # EN GND, right column VM M1 M2 VIN GND (both top to bottom).
    return two_row("Pololu_MAX14870_Carrier",
                   "Pololu #2961 MAX14870 single brushed DC motor driver carrier (md30a), "
                   "2x5 pins 2.54 mm, columns 12.7 mm apart, board 15.2x12.7 mm; "
                   "source Pololu dimension diagram",
                   "Pololu MAX14870 motor driver carrier", 15.24, 12.7,
                   ["PWM", "DIR", "FLT", "EN", "GND"], ["VM", "M1", "M2", "VIN", "GND"])


def drv8801_footprint():
    # Pololu md21a drawing (15 Jun 2017, #2136): board 15.24 x 15.24 (drawn 15.2);
    # two columns of 6 pins, 12.70 apart, 1.27 from the side edges, pitch 2.54,
    # drill 1.02. Top view: left column VDD BRK SLP DIR PWM GND, right column
    # FLT CS VMM OUT- OUT+ GND (both top to bottom).
    return two_row("Pololu_DRV8801_Carrier",
                   "Pololu #2136 DRV8801 single brushed DC motor driver carrier (md21a), "
                   "2x6 pins 2.54 mm, columns 12.7 mm apart, board 15.2x15.2 mm; "
                   "source Pololu dimension diagram",
                   "Pololu DRV8801 motor driver carrier", 15.24, 15.24,
                   ["VDD", "BRK", "SLP", "DIR", "PWM", "GND"],
                   ["FLT", "CS", "VMM", "OUT-", "OUT+", "GND"])


def encoder_footprint():
    # Pololu 0J1253 (enc03a, 17 Jan 2017, #2598 old version): board 11.6 wide,
    # 10.6 high, rounded top; 6 pads pitch 2.00, drill 0.89, 1.00 above the bottom
    # edge, outer pads 0.80 from the side edges; shaft hole 1.63 at 5.9 above the
    # bottom edge, motor terminal holes 1.63, 3.63 left/right of the shaft.
    # Pad order (top view, left->right) M1 M2 VCC A B GND from the silkscreen in
    # Pololu's isometric view; verify on a real board.
    W, H = 11.6, 10.6
    yb = H - 1.0
    fp = Fp("Pololu_MMG_Encoder_enc03a",
            "Pololu magnetic encoder board for micro metal gearmotors, old version #2598 "
            "(enc03a), 6 pads 2.00 mm (M1 M2 VCC A B GND), motor terminal holes; "
            "source Pololu dimension diagram 0J1253",
            "Pololu encoder micro metal gearmotor", 0.8, yb)
    r = H - 5.9  # corner radius so that the top is 10.6 above the bottom edge
    # Fab outline with rounded top corners
    fp.line(0, H, W, H, "F.Fab", 0.1)
    fp.line(0, H, 0, r, "F.Fab", 0.1)
    fp.line(W, H, W, r, "F.Fab", 0.1)
    fp.line(r, 0, W - r, 0, "F.Fab", 0.1)
    import math
    c = math.cos(math.radians(45))
    fp.arc(0, r, r - r * c, r - r * c, r, 0, "F.Fab", 0.1)
    fp.arc(W - r, 0, W - r + r * c, r - r * c, W, r, "F.Fab", 0.1)
    fp.rect(-0.25, -0.25, W + 0.25, H + 0.25, "F.CrtYd", 0.05)
    fp.line(-0.11, H + 0.11, W + 0.11, H + 0.11, "F.SilkS", 0.12)
    for k in range(6):
        fp.pad(str(k + 1), 0.8 + 2.0 * k, yb, 0.89, 1.5, square=(k == 0))
    pin_labels(fp, [(n, 0.8 + 2.0 * k, yb) for k, n in
                    enumerate(["M1", "M2", "VCC", "A", "B", "GND"])], 0, -1.6, 0.5)
    ys = H - 5.9
    fp.pad("1", W / 2 - 3.63, ys, 1.63, 2.3)
    fp.pad("2", W / 2 + 3.63, ys, 1.63, 2.3)
    fp.npth(W / 2, ys, 1.63)
    fp.text("${REFERENCE}", W / 2, 2.2, "F.Fab", 0.8)
    return fp, (W / 2, -1.2), (W / 2, H + 1.2)


def write_footprints():
    d = ROOT / "footprints" / f"{LIB}.pretty"
    d.mkdir(parents=True, exist_ok=True)
    for make in (teensy_footprint, vl6180x_footprint, d24v5_footprint, encoder_footprint,
                 vl53_footprint, s7v8_footprint, u1v10_footprint, max14870_footprint,
                 drv8801_footprint):
        fp, ref, val = make()
        out = d / f"{fp.name}.kicad_mod"
        out.write_text(fp.render(ref, val), encoding="utf-8")
        print(" ", out.relative_to(ROOT))


if __name__ == "__main__":
    write_symbols()
    write_footprints()
