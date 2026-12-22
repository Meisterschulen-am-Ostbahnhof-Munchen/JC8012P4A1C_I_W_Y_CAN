# JC8012P4A1C keypad v3 (backlit, on FPC3)

Third generation of the keypad, made after the concept
[../../concepts/connector_swap.md](../../concepts/connector_swap.md): the keypad hangs on
**FPC3 "EXTEND1"** of the display board (the CAN board v3 moves to FPC4), key matrix **and**
LED data run on the one FFC, and J1 sits directly under the cable groove of the frame, so
the FFC needs no 90° fold. Successor of the keypads of variant 2 (12 keys) and 2b (backlight
with WL-ICLED); the earlier revisions are removed from the repository (git history). KiCad 10 project.

![keypad](docs/keypad_iso.png)

| front (keys, LEDs) | back (J1, J2, level shifter, capacitors) |
|---|---|
| ![front](docs/keypad_front.png) | ![back](docs/keypad_back.png) |

Schematic: [docs/JC8012P4A1C_keypad_v3_schematic.pdf](docs/JC8012P4A1C_keypad_v3_schematic.pdf).

The front side (keys, diodes, LEDs, spacers), the key matrix, the LED chain, the sandwich with
plexiglass and foil and the mounting in the frame are unchanged from the earlier revisions and
described below. Foil and plexiglass files (from variant 2b, unchanged):
[docs/folika_keypad_12_2b_print.pdf](docs/folika_keypad_12_2b_print.pdf),
[docs/folika_keypad_12_2b.dxf](docs/folika_keypad_12_2b.dxf).

## What is new compared to 2b

- **J1 to FPC3**, new pinout (below). Matrix and LED data on the FFC, no LED data from the CAN board any more.
- **J1 turned by 90°**, opening towards the long edge next to the display, centre at x = 141.9,
  y = 62.5 (37.5 mm from the top edge of the PCB), in line with the cable groove of
  `../../mechanics/frame_keypad.step` (groove middle frame y = 37.6). The FFC comes flat
  through the groove under the back plate, down the wall of the keypad chamber and straight into J1.
- **J2 = Würth WR-WTB 653104131822 (4 pin)**, the same socket as J3 (5 V to the display) on the
  CAN board, for **5 V only**: pin 1 +5V, pin 4 GND, pins 2/3 free. The 3 pin socket of 2b is gone.
- U1, R1, R2, C1, C2 moved above J1.

## J1 / FPC3 "EXTEND1"

Würth WR-FPC 68711414522 (14 pin, 0.5 mm, bottom contact) on the back. The GPIO list is only
valid with a cable that connects pin n to pin n.

| J1 / FPC3 pin | GPIO | Net | Use |
|---|---|---|---|
| 1, 2 | – | GND | GND |
| 3 | GPIO45 | OUT0 | matrix output |
| 4 | GPIO46 | OUT1 | matrix output |
| 5 | GPIO47 | OUT2 | matrix output |
| 6 | GPIO48 | IN3 | matrix input |
| 7 | GPIO5 | IN0 | matrix input |
| 8 | GPIO4 | IN1 | matrix input |
| 9 | GPIO3 | IN2 | matrix input |
| 10 | GPIO2 | LED_DATA_IN | LED data (3.3 V) to U1 74AHCT1G125 (R1 100k pull-down) |
| 11, 12 | – | – | **not connected**: I²C of the audio codec on the display board |
| 13, 14 | – | – | VDDA, not used |

Key numbering as on the CCI 60 terminal, seen from the front: F1-F6 in the
outer (right) column, F7-F12 in the column next to the display, each top to
bottom. The reference designators follow it: Sn is key Fn, Dn its diode.
3 x 4 matrix with one diode per key (no ghost keys), read by
[keyboard_button](https://docs.espressif.com/projects/esp-iot-solution/en/latest/input_device/keyboard_button.html)
of esp-iot-solution: the outputs drive high one after another, the inputs use the
internal pull-down (`active_level = 1`).

| Row | left column, next to the display | right column, outer |
|---|---|---|
| 1 | F7 OUT0 / IN0 | F1 OUT0 / IN1 |
| 2 | F8 OUT0 / IN2 | F2 OUT0 / IN3 |
| 3 | F9 OUT1 / IN0 | F3 OUT1 / IN1 |
| 4 | F10 OUT1 / IN2 | F4 OUT1 / IN3 |
| 5 | F11 OUT2 / IN0 | F5 OUT2 / IN1 |
| 6 | F12 OUT2 / IN2 | F6 OUT2 / IN3 |

Key pitch 22.56 mm vertical (active area of the LCD 135.36 mm / 6, so every key
is level with one soft key field of the screen) and 24 mm horizontal.

### Firmware

```c
keyboard_btn_config_t cfg = {
    .output_gpios = (int[]){45, 46, 47},       // OUT0, OUT1, OUT2
    .output_gpio_num = 3,
    .input_gpios = (int[]){5, 4, 3, 48},       // IN0, IN1, IN2, IN3
    .input_gpio_num = 4,
    .active_level = 1,
    .debounce_ticks = 2,
    .ticks_interval = 500,
    .enable_power_save = false,
};
// LED chain: RMT on GPIO2 (encoder below)
```

### LED chain

| LED | index | position |
|---|---|---|
| LED1-LED6 | 0-5 | windows of F7-F12 (left column, top to bottom) |
| LED7-LED12 | 6-11 | windows of F6-F1 (right column, bottom to top) |
| LED13-LED18 | 12-17 | background, side views in the centre strip, top to bottom |

The 2121 take 48 bit per LED (per colour 4 bit current + 12 bit PWM), the side views
24 bit (8 bit per colour, like WS2812). Both use the same bit timing (T0H 0.3 µs,
T1H 0.9 µs, period 1.2 µs). The chain therefore needs its own encoder (RMT) instead of
the stock `led_strip` component: 12 x 48 bit, then 6 x 24 bit, then the reset
(at least 200 µs, the side views need it; the 2121 need 50 µs). Night: current gain 0-1
and PWM a few counts of 4095 for the windows, the side views on 1-3 of 255.
**BI** (bypass input) of the 2121 is tied to GND, the bypass is not used.

## Sandwich, plexiglass and foil

| Layer | Thickness |
|---|---|
| PU foil, printed, 3M 468MP adhesive, no adhesive in the key fields | rest |
| plexiglass 3 mm with pockets for the keys, 3M 300LSE adhesive | 3.0 mm + adhesive |
| PCB FR4 | 1.6 mm |
| **total (flat part, measured at the edge)** | **5.5 mm** |

- Outline 48 x 150 mm, corner radius 1.5 mm, the same for foil, plexiglass and PCB.
- Plexiglass (glass clear): 16.3 x 16.3 mm pockets for the keys, dia 6.6 mm holes for the
  spacers H1-H4, a notch 5.8 x 1.45 mm per pocket for the diode, merged with a 3 x 3 mm
  pocket for the window LED at the outer top corner, and 6 pockets 4.75 x 4.0 mm in the
  centre strip for the side views and their 100n (C15-C20). In the 2nd row the LED pocket
  is extended inwards by 1.4 x 2.9 mm for C4 / C13. The other 100n (C3, C5-C12, C14) sit in
  the existing key pockets. Every part of the front has at least 0.2 mm clearance to the
  pocket walls (keys 0.15 mm), checked against the PCB.
- Foil: window dia 3 mm, translucent white, centre 8.6 mm beside and 9.6 mm above the key
  centre. Key fields and the grey background printed translucent (no opaque underprint),
  labels black. No adhesive over the windows (dia 4 mm). The actuator (4.3 mm above the
  PCB) pushes the foil about 0.4 mm outwards.
- Drawing for Folika (1:1, A4) and DXF: [docs/folika_keypad_12_2b.pdf](docs/folika_keypad_12_2b.pdf),
  [docs/folika_keypad_12_2b.dxf](docs/folika_keypad_12_2b.dxf), made by `docs/make_folika_2b.py`
  (PyMuPDF + shapely; the school logo comes from `docs/logo_source_folika_keypad_12.pdf`).
- Print file, foil only: print image with 2 mm bleed and the cut line as a magenta hairline,
  1:1 on a 58 x 160 mm page, labels and logo as curves (CorelDraw imports it directly):
  [docs/folika_keypad_12_2b_print.svg](docs/folika_keypad_12_2b_print.svg),
  [docs/folika_keypad_12_2b_print.pdf](docs/folika_keypad_12_2b_print.pdf).
- Make a sample first and check how the light spreads and the colours look.

## Mounting in the frame

- The sandwich lies in a pocket of the frame. The foil is **2 mm behind the
  glass front** of the display (z = 23 in frame coordinates, glass z = 25), the
  domes over the actuators stay about 1.5 mm behind the glass plane, so nothing
  is pressed when the unit lies on its front. The frame edge protects the edge
  of the foil.
- The back of the PCB rests on a ledge of the frame (z = 17.5).
- H1-H4: Würth WA-SMSI 9774030151R, SMD steel spacers M2.5, L 3 mm, soldered on
  the front side in the same reflow run as the keys. They sit in the holes of
  the plexiglass, 0.1 mm or more below the foil.
- Screws **M2.5 x 10 with washer ISO 7089 M2.5** (0.5 mm) from behind through the
  5.5 mm lugs of the frame and the PCB into the spacers (2.4 mm thread engagement,
  tip 0.6 mm below the top of the spacer). **Do not use longer screws and do not
  leave the washer out**, the tip would reach the foil. Max. 0.35 Nm (spacer).
- The key forces go into the ledge, the screws only hold the sandwich.

**VO4 must be switched on at 3.3 V before the matrix is scanned.** GPIO39-48 are supplied
from ESP_LDO_VO4 (VDDPST_5, the same supply as the SD card). VO4 is off after reset and is only
enabled by software (LDO channel 4, e.g. `esp_ldo_acquire_channel()` with 3300 mV), also when
the SD card is not used. Keep it at 3.3 V: SD card without UHS-I (no switching to 1.8 V). At
1.8 V the outputs only reach about 1.5 V behind the diodes and the keys do not react (nothing
is overdriven: the outputs are on the 1.8 V capable domain, three of the inputs on 3.3 V).
GPIO2-5 are on VDDPST_1 (fixed 3.3 V), so the LED data does not depend on VO4.

## J2 (5 V from the CAN board v3)

Würth WR-WTB 653104131822 (4 pin, 1.25 mm, SMT horizontal) on the back below J1, centre
y = 75.8, opening towards the display edge like J1. Same pinout as J3 of the CAN board:

| Pin | Signal |
|---|---|
| 1 | +5V |
| 2, 3 | free |
| 4 | GND |

Cable: housing 653004113322 on both ends, only positions 1 and 4 fitted, the same
pre-crimped wires as the 5 V cable of the display, only the length differs. Pins 2/3 stay free
on purpose: plugged into CN2 of the display by mistake, the cable still only carries 5 V/GND
(CN2 pins 2/3 are UART0). The 2 wires run together with the FFC through the groove.

The front of J2 is 5.3 mm away from the wall of the keypad chamber, room for the plug.

## PCB

48 x 150 mm, 1.6 mm, 4 layers: In1.Cu GND plane, In2.Cu +5V plane. J1 fan-out on B.Cu,
partly under the body of J1 (J1 moved 10 mm towards the middle of the board, body from PCB
x 139.22): LED data, IN2 and IN0 run to the west on B.Cu, IN1, IN3 and OUT0 change to F.Cu
below the key S8, OUT1, OUT2 and GND leave J1 to the east. C15-C20 (100 nF of the background LEDs LED13-LED18) sit on the back directly behind their LED, each with its own via pair 1 mm from the supply pins. The IN0
trunk runs at x = 130.35 next to the LED chain. Checked in FreeCAD with `frame_keypad.step`
(J1 at x 129.22): J1 0.5 mm, J2 5.3 mm from the frame; the chamber is free from 128.7.
ERC, DRC and schematic parity: no errors.

## Parts

[production/JC8012P4A1C_keypad_v3_bom.csv](production/JC8012P4A1C_keypad_v3_bom.csv),
interactive BOM [production/JC8012P4A1C_keypad_v3_ibom.html](production/JC8012P4A1C_keypad_v3_ibom.html).

| Ref | Part |
|---|---|
| S1-S12, D1-D12, H1-H4, J1 | as variant 2 |
| LED1-LED12 | Würth WL-ICLED 1312121320437 (2121, RGB, 12 bit) |
| LED13-LED18 | Würth WL-ICLED 1313210530000 (side view 3210, RGB) |
| J2 | Würth WR-WTB 653104131822 |
| U1 | TI SN74AHCT1G125DBVR (SOT-23-5) |
| R1 | 100k 0603, R2 33 R 0603 (Yageo) |
| C1 | 10 µF 50 V 1210 Würth 885012209073 |
| C2-C20 | 100 nF 0603 Würth 885012206095 |

## Manufacturing

Gerber and drill files: `production/JC8012P4A1C_keypad_v3_gerber.zip` (4 layers, 1.6 mm).
Two sided assembly: back first (J1, J2, U1, R1, R2, C1, C2), then the front.

**2026-12-22, in work (gerbers / iBOM not yet regenerated):** the 18 x 100n C3-C20 moved
from the back to the front (C3-C14 sat on the 3 mm ledge of the frame where the PCB rests),
each pad with its own via to the GND / +5V plane. Next step: a daughter board with J1, J2,
U1, R1, R2, C1, C2 on a Würth WR-PHD 2x6 (pin header 61031221121 SMD on the keypad back,
bottom entry socket 610312243021 on the daughter board, stack about 8.9 mm, 18 mm free),
so both boards can be reflowed on a hot plate from one side. Nets over the header: +5V x2,
GND x2, LD0, OUT0-OUT2, IN0-IN3. Commands as
for the back plate (see `../backplate/README.md`) with the project name `JC8012P4A1C_keypad_v3`
and the copper layers `F.Cu,In1.Cu,In2.Cu,B.Cu`.

## Open points

- FFC from FPC3 to J1: 152 mm or 200 mm (2026-12-22, exact length is being measured on the
  test assembly); type (contacts on the same or opposite sides) still to be checked; pin 1 must end on pin 1 (pin 1 of J1 is at the end towards J2).
- Check on the real frame that the J2 plug and the 2 wires fit between J2 and the chamber wall.
- Firmware: new pins, VO4 at 3.3 V, RMT encoder for the mixed chain (48 bit / 24 bit).
