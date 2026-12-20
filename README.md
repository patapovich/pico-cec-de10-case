# Pico-CEC case for the DE10-Nano (MiSTer)

Screwless 3D-printed case for a [Pico-CEC](https://github.com/gkoh/pico-cec) / [CEC_Enabler](https://github.com/LaserBearIndustries/CEC_Enabler) dongle that fits next to the DE10-Nano power plug.

![Assembled, with cables](cec-turn-koottuna.png)

**Status: not test-printed yet.** Fit is checked in the model only.

- Parts: Seeed XIAO RP2040 and a WP-905 HDMI male/female adapter board (28 × 29.5 mm, holes 22 × 17 mm)
- 13.9 mm high, two parts, no screws, no supports
- USB-C exits on the side, so it does not collide with the HDMI cable
- One side is set back for a long power plug (up to about 9.5 mm thick beside the board)
- Pin holes for BOOT and RESET

## Print

| File | Use |
|---|---|
| `cec-turn-A1mini.3mf` | Ready project: Bambu A1 mini, 0.4 mm nozzle, matte PLA |
| `cec-turn.3mf`, `cec-turn-*.stl` | Any other printer |

0.2 mm layers, 3 walls, 15 % infill, no supports. PETG is the better choice for the lid if you open it often.

## Assemble

1. Cut the rear corner of the HDMI board on the power plug side: 5 mm across × 8.5 mm along. Check the traces on your own board first.
2. Solder four thin wires (28–30 AWG, about 45 mm). Verify the HDMI pins with a multimeter; pin 18 is 5 V.

   | HDMI pin | XIAO |
   |---|---|
   | 13 CEC | D10 |
   | 15 SCL | D5 |
   | 16 SDA | D4 |
   | 17 GND | GND |

3. Cover the exposed board edge and the underside of the XIAO with Kapton tape.
4. Put the XIAO into the lid, USB-C end first, and press the other end until it clicks.
5. Set the HDMI board on the pins. Hook the lid in on the power plug side, then press the USB-C side down.

## Change the model

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python turn_case.py
```

Dimensions are at the top of `turn_case.py`. The script writes the STL and 3MF files and runs the fit checks.

MIT license. Based on the Pico-CEC enclosure by Guo-Rong Koh.
