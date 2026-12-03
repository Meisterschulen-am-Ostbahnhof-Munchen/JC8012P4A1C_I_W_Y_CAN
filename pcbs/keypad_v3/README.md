# JC8012P4A1C keypad v3 (backlit, on FPC3)

Third generation of the keypad, made after the concept
[../../concepts/connector_swap.md](../../concepts/connector_swap.md): the keypad hangs on
**FPC3 "EXTEND1"** of the display board (the CAN board v3 moves to FPC4), key matrix **and**
LED data run on the one FFC, and J1 sits directly under the cable groove of the frame, so
the FFC needs no 90° fold. Based on `../keypad_2b` (backlight with WL-ICLED). KiCad 10 project.

![keypad](docs/keypad_iso.png)

| front (keys, LEDs) | back (J1, J2, level shifter, capacitors) |
|---|---|
| ![front](docs/keypad_front.png) | ![back](docs/keypad_back.png) |

Schematic: [docs/JC8012P4A1C_keypad_v3_schematic.pdf](docs/JC8012P4A1C_keypad_v3_schematic.pdf).

The front side (keys, diodes, LEDs, spacers), the key matrix, the LED chain, the sandwich with
plexiglass and foil and the mounting in the frame are the same as in `../keypad_2b/README.md`
and `../keypad/README.md`. The foil and plexiglass files of variant 2b are used unchanged:
[../keypad_2b/docs/folika_keypad_12_2b_print.pdf](../keypad_2b/docs/folika_keypad_12_2b_print.pdf),
[../keypad_2b/docs/folika_keypad_12_2b.dxf](../keypad_2b/docs/folika_keypad_12_2b.dxf).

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

The matrix (which key is OUT x / IN y) is unchanged, see `../keypad/README.md`.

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
// LED chain: RMT on GPIO2 (encoder as described in ../keypad_2b/README.md)
```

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
Two sided assembly as variant 2b: back first (J1, J2, U1, R, C), then the front. Commands as
for the back plate (see `../backplate/README.md`) with the project name `JC8012P4A1C_keypad_v3`
and the copper layers `F.Cu,In1.Cu,In2.Cu,B.Cu`.

## Open points

- FFC from FPC3 to J1: length and type (contacts on the same or opposite sides) with a paper
  strip on the test assembly; pin 1 must end on pin 1 (pin 1 of J1 is at the end towards J2).
- Check on the real frame that the J2 plug and the 2 wires fit between J2 and the chamber wall.
- Firmware: new pins, VO4 at 3.3 V, RMT encoder for the mixed chain (48 bit / 24 bit).
