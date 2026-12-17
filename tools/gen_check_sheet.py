#!/usr/bin/env python3
"""Build docs/check_sheet.pdf: all footprints at 1:1 for checking against real boards.

Needs KiCad (kicad-cli) and Google Chrome. Run from the repository root after gen_lib.py:
    python3 tools/gen_check_sheet.py
Print the PDF at 100 % (no "fit to page") and check the 50 mm scale bar first.
"""

import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KICAD_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PARTS = [
    ("Teensy_4.1", "Teensy 4.1 (PJRC), top view, USB left",
     "Bottom row, left to right (pads 1-24): GND 0 1 2 3 4 5 6 7 8 9 10 11 12 3.3V 24 25 26 27 28 29 30 31 32. "
     "Top row, left to right (pads 48-25): VIN GND 3.3V 23 22 21 20 19 18 17 16 15 14 13 GND 41 40 39 38 37 36 35 34 33. "
     "Inner column, top to bottom (pads 53-49): ON/OFF PROGRAM GND 3.3V VBAT."),
    ("Pololu_VL6180X_Carrier", "Pololu #2489 VL6180X carrier, top view (components up)",
     "Pads 1-7, top to bottom: VDD VIN GND SDA SCL GPIO0/CE GPIO1. "
     "Check: VDD at the end next to the small regulator."),
    ("Pololu_D24V5Fx", "Pololu D24V5Fx (#2840-#2847), top view (components up)",
     "Pads 1-4, right to left: SHDN VIN GND VOUT. Check: SHDN at the end next to the inductor."),
    ("Pololu_MMG_Encoder_enc03a", "Pololu encoder #2598 (old version, enc03a), top view (sensors up)",
     "Pads 1-6, left to right: M1 M2 VCC A B GND; big holes = motor terminals M1 (left), M2 (right). "
     "Check the order against the silkscreen on the back of the board."),
]


def main():
    out = ROOT / "docs" / "check_sheet.pdf"
    out.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run([KICAD_CLI, "fp", "export", "svg", "-o", str(tmp),
                        "--layers", "F.Cu,F.SilkS,F.Fab", "--black-and-white",
                        str(ROOT / "footprints" / "Pololu_Teensy.pretty")],
                       check=True, capture_output=True)
        blocks = []
        for name, title, pins in PARTS:
            blocks.append(f'<section><h2>{title}</h2><img src="{name}.svg"><p>{pins}</p></section>')
        html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 12mm; }}
body {{ font: 10pt Helvetica, Arial, sans-serif; }}
h1 {{ font-size: 14pt; margin: 0 0 2mm; }} h2 {{ font-size: 11pt; margin: 5mm 0 1mm; }}
p {{ margin: 1mm 0; }} section {{ break-inside: avoid; }}
.bar {{ width: 50mm; height: 3mm; border: .3mm solid #000; border-top: 0; }}
</style></head><body>
<h1>kicad-pololu-teensy: 1:1 check sheet</h1>
<p>Print at 100 % (no scaling). The bar below must measure exactly 50 mm. Lay the real board on each drawing.</p>
<div class="bar"></div><p>50 mm</p>
{''.join(blocks)}
<p style="margin-top:6mm">CC BY 4.0, Spitzlsperger Technologies GmbH (blueberrye.io). Not affiliated with Pololu or PJRC.</p>
</body></html>"""
        (tmp / "sheet.html").write_text(html, encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", f"file://{tmp / 'sheet.html'}"],
                       check=True, capture_output=True)
    print(" ", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
