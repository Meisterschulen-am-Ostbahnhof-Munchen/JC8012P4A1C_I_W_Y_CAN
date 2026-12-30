# JC8012P4A1C keypad v3, daughter board (connectors and level shifter)

Small board that plugs onto the back of the keypad v3 ([../keypad_v3](../keypad_v3)). It carries all
parts that used to sit on the back of the keypad: the FFC connector J1 to FPC3 "EXTEND1" of the
display board, the 5 V socket J2, the level shifter U1 for the LED data and R1, R2, C1, C2.
All parts are on the top side (away from the keypad), so the board is reflowed in one run on a
hot plate. The keypad itself is now also assembled from one side only (plus the two SMD pin headers).
KiCad 10 project, the footprints come from `../keypad_v3/lib`.

| top (all parts, away from the keypad) | bottom (towards the keypad) |
|---|---|
| ![top (all parts, away from the keypad)](docs/daughter_iso.png) | ![bottom (towards the keypad)](docs/daughter_iso_back.png) |

Schematic: [docs/JC8012P4A1C_keypad_v3_daughter_schematic.pdf](docs/JC8012P4A1C_keypad_v3_daughter_schematic.pdf).

## Connection to the keypad

Two Würth WR-PHD **610306243021** SMD sockets 2 x 3, 2.54 mm, **bottom entry**: the pins of the
keypad headers J3 / J4 (61030621121) come through the 1.1 mm holes of the daughter board from
below into the sockets on the top side. J3 at the top end, J4 above J2 at the lower end of the board,
about 33 mm apart, which gives a stable seat. Stack about 8.9 mm (header insulator 2.54 mm +
PCB 1.6 mm + socket 4.7 mm), 18 mm are free behind the keypad.

| Pin | J3 (top) | J4 (bottom) |
|---|---|---|
| 1 | GND | GND |
| 2 | +5V | +5V |
| 3 | IN0 | IN1 |
| 4 | IN2 | OUT1 |
| 5 | LD0 (LED data 5 V, from R2) | IN3 |
| 6 | OUT0 | OUT2 |

## J1, J2, U1

- **J1** Würth WR-FPC 68711414522 (14 pin, 0.5 mm, bottom contact), opening towards the display
  edge, at the same place (x = 141.9, y = 62.5 in keypad coordinates) as on the first v3 keypad, under the
  cable groove of the frame. 11 mm free between J1 and the wall of the keypad chamber, room to bend the FFC. LED data on pin 3 (GPIO45) next to GND on pin 2, OUT0 on pin 10 (GPIO2), see [../keypad_v3/README.md](../keypad_v3/README.md#j1--fpc3-extend1-on-the-daughter-board).
- **J2** Würth WR-WTB 653104131822 (4 pin, 1.25 mm): pin 1 +5V, pin 4 GND, pins 2 / 3 free.
  Below J4 (centre y = 92.2), also 11 mm in front of the chamber wall, room for the plug and the wires.
- **U1** SN74AHCT1G125 lifts the LED data (GPIO45, 3.3 V) to 5 V, R1 100k pull-down keeps the chain
  dark without data, R2 33 R in series to LED1 (over J3 pin 5). C1 10 µF, C2 100 nF.
- **C3** 220 pF NP0 0603 (Würth 885012006010) from the LED data input of U1 to GND: filter at the
  data input of the LED board as recommended by Würth ANO013 (MCU and LEDs on separate boards).
  The output of the ESP32-P4 on the display board cannot be filtered.

## PCB

21 x 56.5 mm, 1.6 mm, 2 layers, GND zone on both sides, stitched with
GND vias about every 5 mm. In keypad coordinates the board covers
x 129.5-150.5 / y 43-99.5 (it is mirrored: the top side of the daughter board faces away from the
keypad). ERC, DRC and schematic parity: no errors.

## Parts

[production/JC8012P4A1C_keypad_v3_daughter_bom.csv](production/JC8012P4A1C_keypad_v3_daughter_bom.csv),
interactive BOM [production/JC8012P4A1C_keypad_v3_daughter_ibom.html](production/JC8012P4A1C_keypad_v3_daughter_ibom.html).

| Ref | Part |
|---|---|
| J1 | Würth WR-FPC 68711414522 |
| J2 | Würth WR-WTB 653104131822 |
| J3, J4 | Würth WR-PHD 610306243021 (SMD socket 2 x 3, bottom entry) |
| U1 | TI SN74AHCT1G125DBVR (SOT-23-5) |
| R1 | 100k 0603 Yageo RC0603FR-07100KL |
| R2 | 33 R 0603 Yageo RC0603FR-0733RL |
| C1 | 10 µF 50 V 1210 Würth 885012209073 |
| C2 | 100 nF 0603 Würth 885012206095 |
| C3 | 220 pF NP0 0603 Würth 885012006010 |

## Manufacturing

Gerber and drill files: `production/JC8012P4A1C_keypad_v3_daughter_gerber.zip` (2 layers, 1.6 mm).
Commands as for the back plate (see `../backplate/README.md`) with the project name
`JC8012P4A1C_keypad_v3_daughter`. Stencil for the top side only.

## Open points

- Check on the real frame that the FFC runs well from the cable groove into J1. J1 sits 4.1 mm further back
  than on the first v3 keypad (header insulator 2.54 mm + PCB 1.6 mm). In the 3D model nothing touches: 0.8 mm
  between the board and the chamber wall.
