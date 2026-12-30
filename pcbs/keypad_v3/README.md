# JC8012P4A1C keypad v3 (backlit, on FPC3)

Third generation of the keypad, made after the concept
[../../concepts/connector_swap.md](../../concepts/connector_swap.md): the keypad hangs on
**FPC3 "EXTEND1"** of the display board (the CAN board v3 moves to FPC4), key matrix **and**
LED data run on the one FFC, and J1 sits directly under the cable groove of the frame, so
the FFC needs no 90° fold. J1, J2 and the level shifter sit on a small **daughter board**
([../keypad_v3_daughter](../keypad_v3_daughter)) that plugs onto two 2 x 3 pin headers J3 / J4 on the
back of the keypad: both boards are assembled from one side only and can be reflowed on a hot plate. Successor of the keypads of variant 2 (12 keys) and 2b (backlight
with WL-ICLED); the earlier revisions are removed from the repository (git history). KiCad 10 project.

| front (keys, LEDs, all 100n) | back (pin headers J3 / J4 for the daughter board, R3 / R4) |
|---|---|
| ![front, iso](docs/keypad_iso.png) | ![back, iso](docs/keypad_iso_back.png) |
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
- **2026-12-22: daughter board.** J1, J2, U1, R1, R2, C1, C2 moved to the daughter board
  [../keypad_v3_daughter](../keypad_v3_daughter). The keypad back only carries the two SMD pin
  headers J3 (top) and J4 (bottom), Würth WR-PHD 61030621121 (2 x 3, 2.54 mm); the daughter board
  sits on them with two bottom entry sockets 610306243021. The 18 x 100n C3-C20 moved to the front
  (C3-C14 sat on the 3 mm ledge of the frame where the PCB rests), each pad with its own via to the
  GND / +5V plane. **The keypad is now assembled from the front only, plus J3 / J4 and R3 on the back.**

## J3 / J4 (to the daughter board)

Würth WR-PHD 61030621121, SMD pin header 2 x 3, 2.54 mm, insulator 2.54 mm, pins 6 mm. Seen from the
back: J3 centre x 142.5 / y 48.0, J4 centre x 143.5 / y 81.0 (PCB coordinates). The same pin numbers
are on the sockets of the daughter board.

| Pin | J3 (top) | J4 (bottom) |
|---|---|---|
| 1 | GND | GND |
| 2 | +5V | +5V |
| 3 | IN0 | IN1 |
| 4 | IN2 | OUT1 |
| 5 | LD0 (LED data 5 V into LED1) | IN3 |
| 6 | OUT0 | OUT2 |

Stack: header insulator 2.54 mm + daughter board 1.6 mm + socket 4.7 mm, about 8.9 mm in total behind
the keypad PCB (18 mm free behind the keypad). The 12 pins give a stable seat, the daughter board
probably needs no extra fixing.

## J1 / FPC3 "EXTEND1" (on the daughter board)

Würth WR-FPC 68711414522 (14 pin, 0.5 mm, bottom contact) on the daughter board. The GPIO list is only
valid with a cable that connects pin n to pin n.

| J1 / FPC3 pin | GPIO | Net | Use |
|---|---|---|---|
| 1, 2 | – | GND | GND |
| 3 | GPIO45 | LED_DATA_IN | LED data (3.3 V) to U1 74AHCT1G125 (R1 100k pull-down, C3 220 pF), next to GND (pin 2) |
| 4 | GPIO46 | OUT1 | matrix output |
| 5 | GPIO47 | OUT2 | matrix output |
| 6 | GPIO48 | IN3 | matrix input |
| 7 | GPIO5 | IN0 | matrix input |
| 8 | GPIO4 | IN1 | matrix input |
| 9 | GPIO3 | IN2 | matrix input |
| 10 | GPIO2 | OUT0 | matrix output |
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

> **Only for the new daughter board (LED data on pin 3 / GPIO45, OUT0 on pin 10 / GPIO2).** Until
> those boards are built, the existing firmware stays unchanged: outputs `{45, 46, 47}`, LED chain on
> GPIO2.

```c
keyboard_btn_config_t cfg = {
    .output_gpios = (int[]){2, 46, 47},        // OUT0, OUT1, OUT2
    .output_gpio_num = 3,
    .input_gpios = (int[]){5, 4, 3, 48},       // IN0, IN1, IN2, IN3
    .input_gpio_num = 4,
    .active_level = 1,
    .debounce_ticks = 2,
    .ticks_interval = 500,
    .enable_power_save = false,
};
// LED chains: RMT on GPIO45 (frame below)
```

### LED chains

Two chains **in parallel** on the same data line LD0 (5 V, behind U1 and R2), with R3 fitted (default):

| chain | LED | index | position |
|---|---|---|---|
| 1, 2121, 48 bit | LED1-LED6 | 0-5 | windows of F7-F12 (left column, top to bottom) |
| 1, 2121, 48 bit | LED7-LED12 | 6-11 | windows of F6-F1 (right column, bottom to top) |
| 2, side view, 24 bit | LED13-LED18 | 0-5 | background, side views in the centre strip, top to bottom |

The 2121 take 48 bit per LED (R, G, B, per colour 4 bit current + 12 bit PWM), the side views
24 bit (G, R, B, 8 bit per colour, like WS2812). Same bit timing for both: T0H 0.3 µs, T1H 0.9 µs,
period 1.2 µs. The chains are told apart by the pause, the 2121 reset earlier than the side views.
**One RMT transmission per update:**

1. side views: 6 x 24 bit
2. **100 µs LOW**: the 2121 reset, the side views do not
3. LED1-LED3 only, with their right values: 3 x 48 bit (the side views are full and only pass these bits on)
4. **100 µs LOW**: LED1-LED3 take over their values
5. all 2121: 12 x 48 bit
6. at least 300 µs LOW: all take over their data

- The pauses have to be LOW symbols inside the same RMT transmission, not software delays.
- Steps 3 and 4 are against flicker: LED1-LED3 (F7-F9) take in the side view data of step 1 and show wrong
  values until step 4, about 0.3 ms (calculated). Without steps 3 and 4 it is about 0.8 ms, visible when the
  brightness changes. With them no flicker was visible on the converted board and
  all 6 side views stayed right (2026-12-30).
- Send only when something changes.
- Measured on one converted board of the previous version (2026-12-30), with one pause (without steps 3 and 4): 50-160 µs correct; at 40 µs
  a 2121 does not reset, at 200 µs the last side views do. The datasheets only give minimum
  reset times (50 µs / 200 µs), so repeat the test on the first new boards.
- Why not one chain: the 2121 send a 1 with only 0.60 µs HIGH at their output (measured at LED13 DIN),
  the side views need at least 0.75 µs and lost bits. A buffer does not lengthen the pulses.

**Selection with R3 / R4** (0 ohm, 0603, back side above the daughter board; fit one of them, **never both**,
otherwise U1 and the output of LED18 drive against each other):

| fitted | LED1 gets its data from | frame |
|---|---|---|
| **R3** (default) | LD0, chains parallel | 6 steps as above |
| R4 (reserve, not fitted) | DOUT of LED18, one chain: LED13-LED18, then LED1-LED12 | side views 6 x 24 bit, 2121 12 x 48 bit without a pause, then at least 300 µs LOW |

R4 is for the case that the pause does not work reliably on the new boards. It is not tested on a real board yet.
Disadvantage: the side views have no bypass, one failed side view turns off all key windows behind it.

Night: current gain 0-1 and PWM a few counts of 4095 for the windows, the side views on 1-3 of 255.
Checked by eye on the converted board (2026-12-30): all 18 LEDs light evenly in white even at the smallest
steps (2121 gain 0, PWM 1; side views 1 of 255).
**BI** (bypass input) as in the Würth datasheet: BI of LED2-LED12 is connected to DIN of the LED before it,
BI of LED1 to GND. If one of LED1-LED11 fails, the chain goes on behind it. The side views have no BI: if
one of LED13-LED17 fails, the side views behind it stay dark, the key windows are not affected.
The BI tracks run on In3.Cu.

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
  pocket for the window LED at the outer top corner, and 6 pockets 3.8 x 4.0 mm in the
  centre strip for the side views and their 100n (C15-C20, centred above the LED). The 100n of the
  window LEDs (C3-C14) need no pocket of their own: they sit between the diode and the LED,
  in the top row inside the key pocket. Every part of the front has at least 0.2 mm clearance to the
  pocket walls (keys 0.15 mm), checked against the PCB.
- Foil: window dia 3 mm, translucent white, centre 8.6 mm beside and 9.6 mm above the key
  centre. Key fields and the grey background printed translucent (no opaque underprint),
  labels black. No adhesive over the windows (dia 4 mm). The actuator (4.3 mm above the
  PCB) pushes the foil about 0.4 mm outwards.
- Drawing for Folika (1:1, A4) and DXF: [docs/folika_keypad_12_2b.pdf](docs/folika_keypad_12_2b.pdf),
  [docs/folika_keypad_12_2b.dxf](docs/folika_keypad_12_2b.dxf), made by `docs/make_folika_2b.py`
  (PyMuPDF + shapely; the school logo is [docs/logo_meisterschulen.svg](docs/logo_meisterschulen.svg), in the
  official colours).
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
The LED data (GPIO45) is in the VO4 domain as well: at 1.8 V U1 does not see a high level
(V_IH 2.0 V). VO4 is off after reset, R1 keeps the chain dark until the firmware has switched it on.

## J2 (5 V from the CAN board v3, on the daughter board)

Würth WR-WTB 653104131822 (4 pin, 1.25 mm, SMT horizontal) on the daughter board below J4,
centre y = 92.2, opening towards the display edge like J1. Same pinout as J3 of the CAN board:

| Pin | Signal |
|---|---|
| 1 | +5V |
| 2, 3 | free |
| 4 | GND |

Cable: housing 653004113322 on both ends, only positions 1 and 4 fitted, the same
pre-crimped wires as the 5 V cable of the display, only the length differs. Pins 2/3 stay free
on purpose: plugged into CN2 of the display by mistake, the cable still only carries 5 V/GND
(CN2 pins 2/3 are UART0). The 2 wires run together with the FFC through the groove.

The front of J2 is 11 mm away from the wall of the keypad chamber, room for the plug.

**Current:** J2 is rated 1 A per contact (Würth datasheet) and +5V uses one contact. Supply current at J2 of one
converted board of the previous version, all 18 LEDs full white (2121 PWM 4095, side views 255), 2026-12-30:

| 2121 current gain | current | |
|---|---|---|
| 7 | 0.49 A | measured |
| 15 (maximum) | about 0.85 A | extrapolated |

Recommendation for the firmware: gain 7 at most, set the brightness with the PWM.
All LEDs off: 6.5 mA. The 6 side views at full white take about 0.09 A of the total (extrapolated).

## PCB

48 x 150 mm, 1.6 mm, **6 layers**, same stack as the CAN board: In1.Cu GND, In2.Cu +5V, In3.Cu GND,
In4.Cu GND planes; signals on F.Cu and B.Cu, only the BI tracks of the LEDs on In3.Cu.
GND stitching vias about every 10 mm, along the edges and next to signal vias. The GND / +5V vias of the 100n, of the side view LEDs
and of J3 / J4 are placed in the pads, so the vias **must be epoxy filled and capped** (via-in-pad;
otherwise solder is drawn into the holes). C3-C14 sit 2.4 mm from the centre of their LED. Front: keys, diodes, LEDs,
spacers and all 100n (C3-C20). Back: only J3 / J4 and R3 / R4, the matrix and LED nets are routed to them on
B.Cu / F.Cu. **Solder mask white** (silkscreen black): the PCB is the reflector behind the plexiglass, white
gives more and colour neutral light. All parts on the front have their name on the silkscreen, except in the
centre strip (LED13-LED18, C15-C20), where dark text would disturb the background light. ERC, DRC and schematic parity: no errors.

## Parts

[production/JC8012P4A1C_keypad_v3_bom.csv](production/JC8012P4A1C_keypad_v3_bom.csv),
interactive BOM [production/JC8012P4A1C_keypad_v3_ibom.html](production/JC8012P4A1C_keypad_v3_ibom.html).

| Ref | Part |
|---|---|
| S1-S12, D1-D12, H1-H4 | as variant 2 |
| J3, J4 | Würth WR-PHD 61030621121 (SMD pin header 2 x 3, 2.54 mm) |
| LED1-LED12 | Würth WL-ICLED 1312121320437 (2121, RGB, 12 bit) |
| LED13-LED18 | Würth WL-ICLED 1313210530000 (side view 3210, RGB) |
| R3 (R4 not fitted) | 0 ohm 0603, Yageo RC0603JR-070RL, data source of LED1, see LED chains |
| C3-C20 | 100 nF 0603 Würth 885012206095 |

J1, J2, U1, R1, R2, C1, C2 and the sockets: see [../keypad_v3_daughter](../keypad_v3_daughter).

**Footprints and 3D models:** all Würth parts in `lib/Keypad.pretty` and `lib/3dmodels` are the
unchanged files of the official Würth KiCad libraries (WL-ICLED rev26a, WS-TASV rev26c, WA-SMSI
rev26b, WR-WTB rev26c, WR-FPC rev26a, WR-PHD rev26e); only the 3D path points to `${KIPRJMOD}/../keypad_v3/lib/3dmodels`
(works from this project and from the daughter board).
Exception: in the side view LED 1313210530000 the 3D model is turned (rotate -90 0 0, offset 0 0.24 0.5);
in the Würth file the lens points up instead of to the side. Pads and STEP file are the originals.
The WL-ICLED footprints carry the Würth silkscreen with the pin 1 mark. Exception: H1-H4 use `A_Wurth_WA-SMSI_9774030151R_Ring`, a copy of the Würth footprint with the pad
as a ring 4.1 / 6.0 mm: 0.2 mm clearance to the 3.7 mm hole, so that the manufacturer keeps the hole
**non-plated**. The solder paste is cut to the ring, everything else is as in the original.

## Manufacturing

Gerber and drill files: `production/JC8012P4A1C_keypad_v3_gerber.zip` (6 layers, 1.6 mm,
**solder mask white**, via covering "Epoxy Filled & Capped").
Assembly: front (keys, diodes, LEDs, 100n, spacers), then J3 / J4 and R3 (not R4) on the back (SMD, easy to
solder by hand). Commands as for the back plate (see `../backplate/README.md`) with the project
name `JC8012P4A1C_keypad_v3` and the copper layers `F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu`.

## Open points

- J1 now sits 4.1 mm further back (on the daughter board): check on the real frame that the FFC
  runs well from the cable groove into J1.
- ~~FFC from FPC3 to J1~~: Würth 687714200002, 200 mm, type 2 (contacts on opposite sides), pin 1 to pin 1; measured on
  the real part (2026-12-30), 152 mm is just too short. Type 2 because the cable is folded once by 90°: the fold swaps top and bottom.
- No 3D models for J3 / J4 and the sockets yet.
- Check on the real frame that the J2 plug and the 2 wires fit between J2 and the chamber wall.
- Firmware: new pins, VO4 at 3.3 V, RMT frame for the two parallel chains (6 steps, see LED chains), current gain 7 at most (recommendation, see J2).
- Repeat the pause test (30-200 µs) on the first new boards, warm as well.
