# kicad-pololu-teensy

KiCad symbols and footprints for a few popular modules that the official KiCad library does not include. They were made for our own robot shield and are free to use under CC BY 4.0.

| Symbol | Footprint | Part |
|:---|:---|:---|
| `Teensy_4.1` | `Teensy_4.1` | PJRC Teensy 4.1: 2 × 24 outer pins plus the 5-pin column VBAT / 3.3V / GND / PROGRAM / ON/OFF |
| `Pololu_VL6180X_Carrier` | `Pololu_VL6180X_Carrier` | Pololu #2489 VL6180X time-of-flight distance sensor carrier with voltage regulator |
| `Pololu_VL53L0X_Carrier` | `Pololu_ToF_Carrier_irs11a` | Pololu #2490 VL53L0X time-of-flight distance sensor carrier; the footprint also fits the VL53L1X, VL53L3CX and VL53L4CD carriers (same board irs11a) |
| `Pololu_D24V5F3` | `Pololu_D24V5Fx` | Pololu #2842 D24V5F3 3.3 V 500 mA step-down regulator; the footprint fits the whole D24V5Fx family (#2840–#2847) |
| `Pololu_S7V8F3`, `Pololu_S7V8A` | `Pololu_S7V8x` | Pololu #2122 S7V8F3 (3.3 V) and #2118 S7V8A (2.5–8 V adjustable) step-up/step-down regulators; also fits #2123 S7V8F5 |
| `Pololu_U1V10F5` | `Pololu_U1V10Fx` | Pololu #2564 U1V10F5 5 V step-up regulator; also fits #2563 U1V10F3 |
| `Pololu_MAX14870_Carrier` | `Pololu_MAX14870_Carrier` | Pololu #2961 MAX14870 single brushed DC motor driver carrier |
| `Pololu_DRV8801_Carrier` | `Pololu_DRV8801_Carrier` | Pololu #2136 DRV8801 single brushed DC motor driver carrier |
| `Pololu_MMG_Encoder_12CPR` | `Pololu_MMG_Encoder_enc03a` | Pololu magnetic encoder for micro metal gearmotors, 12 CPR, old version #2598 (board enc03a) |

Parts that KiCad already ships, and that you will likely need alongside: `MCU_Microchip_ATmega:ATmega328-P`, `Interface_Expansion:TCA9548APWR`, `Module:Arduino_UNO_R3` (shield outline, also fits Nordic nRF5340 DK / nRF7002 DK and the Pololu DRV8835 shield), `Driver_Motor:Pololu_Breakout_A4988`, and the 2.00 mm pin headers for the encoder cable.

## Installation

1. Clone or download this repository.
2. KiCad → *Preferences → Manage Symbol Libraries* → add `symbols/Pololu_Teensy.kicad_sym` with the nickname `Pololu_Teensy`.
3. KiCad → *Preferences → Manage Footprint Libraries* → add `footprints/Pololu_Teensy.pretty` with the nickname `Pololu_Teensy`.

The symbols already point to `Pololu_Teensy:<footprint>`. The files use the KiCad 8 format and open in KiCad 8, 9 and 10.

## Conventions

- Footprints are top views with the module's component side up, as it sits on your board when plugged into female headers. Pin 1 is at the footprint origin and has a square pad.
- Board outlines are on `F.Fab` and `F.SilkS`, the courtyard is 0.25 mm around the board (Teensy: including the USB connector).
- Pin names are printed on `F.Fab` next to the pads.
- Mounting holes of the Pololu carriers are shown on `F.Fab` only. Add your own holes if you want to screw the module down.
- Pin numbers of the Teensy: pads 1–24 along the row with pin 0 (left to right, USB on the left), pads 25–48 along the opposite row (right to left), pads 49–53 the inner column from VBAT up to ON/OFF. Multiple GND and 3.3V pins are stacked in the symbol.
- The USB host (5 pins), Ethernet (6 pins), bottom-side SD and QSPI pads of the Teensy are not part of the footprint.

## Notes on the parts

- **Teensy 4.1:** I/O pins are 3.3 V and not 5 V tolerant. If you power the Teensy from VIN and also connect USB, cut the VIN/VUSB pads on the bottom of the Teensy (see the PJRC pin card).
- **VL6180X carrier:** SDA and SCL are level-shifted to VIN; GPIO0/CE and GPIO1 are at the 2.8 V VDD level and not 5 V tolerant. All sensors have the I²C address 0x29; use a multiplexer (TCA9548A) or GPIO0/CE to run several.
- **D24V5F3, S7V8x:** SHDN is active low with a 100 kΩ pull-up to VIN on the module; leave it open to run.
- **U1V10Fx:** no shutdown pin; VIN 0.5–5.5 V.
- **MAX14870:** VIN 4.5–36 V with reverse protection, VM is the supply after the protection. PWM and EN are pulled low (EN active low, so the driver is on by default); FLT is open drain without pull-up on the carrier.
- **DRV8801:** VMM 8–36 V; VDD only feeds the on-board pull-ups. DIR has no default, drive it. CS gives about 500 mV/A. Pololu marks this carrier as not recommended for new designs.
- **Encoder #2598 (old version):** does not fit Pololu HPCB motors, only LP, MP and HP motors with extended back shaft. Outputs A and B are pulled up to VCC by 10 kΩ on the encoder board, so with VCC = 5 V they need a level shifter or a lower VCC for 3.3 V logic. Pad pitch is 2.00 mm.

## Sources and verification

Dimensions are taken from the manufacturers' drawings:

- PJRC: Teensy 4.1 dimension drawing and pin cards (rev 4), <https://www.pjrc.com/store/teensy41.html>
- Pololu: dimension diagrams for #2489 (irs09a, 9 Aug 2016), D24V5Fx (reg16a, 24 Apr 2018) and #2598 (enc03a, 17 Jan 2017), linked on the product pages
- Pololu: dimension diagrams for #2490 (irs11a), S7V8x (reg09b), U1V10Fx (reg12b), #2961 (md30a) and #2136 (md21a), linked on the product pages

`docs/check_sheet.pdf` shows all footprints at 1:1. Print it at 100 % and lay the real board on it.

**Status:** Hole positions match the drawings. The pin names of the Pololu boards are printed on the back of the boards; their order was read from Pololu's renderings of the back side and is being checked against real boards (see the changelog). Please open an issue if you find a mistake.

## Regenerating

Everything is generated by `tools/gen_lib.py` (plain Python 3, no dependencies). `tools/gen_check_sheet.py` rebuilds the check sheet; it needs `kicad-cli` and Google Chrome.

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (full text in `LICENSE`, copyright and attribution in `NOTICE`): you may use, change and share these files, also commercially, as long as you give credit, e.g. “KiCad library by Spitzlsperger Technologies GmbH (blueberrye.io)”. Boards you design with these symbols and footprints are yours, with no obligation.

Not affiliated with or endorsed by Pololu Corporation or PJRC. Product names are trademarks of their owners.

## Changelog

| Date | Change |
|:---|:---|
| 2026-12-17 | First version: Teensy 4.1, Pololu #2489, D24V5Fx, encoder #2598 |
| 2026-12-17 | Added VL53L0X carrier (irs11a), S7V8x, U1V10Fx, MAX14870 and DRV8801 carriers; pin names on F.Fab. |
| 2026-12-17 | **Errata `Pololu_D24V5Fx`:** the pin order was mirrored in the first version. Correct (top view, left to right): SHDN, VIN, GND, VOUT, with VOUT next to the inductor. Hole positions unchanged. If you used the first version, swap VIN/VOUT and SHDN/GND on your board. |
