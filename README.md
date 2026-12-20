# Pico-CEC case for the DE10-Nano (MiSTer)

Screwless 3D-printed case for a [Pico-CEC](https://github.com/gkoh/pico-cec) / [CEC_Enabler](https://github.com/LaserBearIndustries/CEC_Enabler) dongle that fits next to the DE10-Nano power plug. For the Seeed XIAO RP2040 and a WP-905 HDMI adapter board.

![Assembled, with cables](cec-turn-koottuna.png)

> **You must cut one corner off the HDMI board:** 5 mm across × 8.5 mm along, at the male plug end on the power plug side. Check the traces on your board first.

**Test-printed: it fits.**

**Print:** `cec-turn-A1mini.3mf` (Bambu A1 mini, matte PLA) or the STL files. 0.2 mm layers, 3 walls, no supports.

**Wire** (28–30 AWG, about 45 mm): HDMI 13 → D10, 15 → D5, 16 → D4, 17 → GND. Check the pins with a multimeter; pin 18 is 5 V.

**Assemble:** tape the exposed board edge and the underside of the XIAO with Kapton. Click the XIAO into the lid, set the HDMI board on the pins, hook the lid in on the power plug side and press the USB-C side down.

**Modify:** edit `turn_case.py`, then `pip install -r requirements.txt && python turn_case.py`.

MIT. Based on the enclosure in [LaserBearIndustries/CEC_Enabler](https://github.com/LaserBearIndustries/CEC_Enabler/tree/main/openscad), a fork of [gkoh/pico-cec](https://github.com/gkoh/pico-cec); original design by Guo-Rong Koh.
