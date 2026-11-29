# JC8012P4A1C CAN & Power Board, variant 2b

The CAN board of `../can_power` with one addition for the backlit keypad
`../keypad_2b`: **J4** brings 5 V, GND and the LED data (GPIO2) to the keypad.
Everything else is unchanged.

ISOBUS / CAN interface (250 kbit/s) for the Guition JC8012P4A1C (ESP32-P4, 10.1")
display, used by [espVT](https://github.com/Meisterschulen-am-Ostbahnhof-Munchen/espVT).
The board is mounted on the back of the display board and powered from the 12 V
board net. It also supplies 5 V to the display board.

KiCad 10 project. Project-local libraries are in `lib/`.

![3D view](docs/board_3d_iso.png)

Top view: [docs/board_3d_top.png](docs/board_3d_top.png)

## Connections

| Connector | Part | Purpose |
|---|---|---|
| J1 | Würth WR-PHD 610110249121 (2×5 pin header, SMT, right angled) | ribbon cable to IDC D-Sub 9 female Würth 618009221923 |
| J2 | Würth WR-FPC 68711414522 (14 pin, 0.5 mm) | FFC to FPC3 "EXTEND1" of the display board |
| J3 | Würth WR-WTB 653104131822 (4 pin, 1.25 mm) | 5 V to CN2 of the display board |
| J4 | Würth WR-WTB 653103131822 (3 pin, 1.25 mm) | 5 V, GND and LED data to J2 of the keypad 2b |

### D-Sub 9 (via ribbon cable on J1)

Pinout of the Müller-Elektronik BASIC-Terminal CAN-ISO connector. It fits the
adapter cable 481595 (D-Sub 9 male to In-Cab CPC-9 female).

| D-Sub | J1 | Signal |
|---|---|---|
| 1 | 1 | CAN_L |
| 2 | 3 | CAN_L |
| 3 | 5 | TBC_GND (see R8) |
| 4 | 7 | CAN_H |
| 5 | 9 | TBC_PWR_in (not used) |
| 6 | 2 | ECU_GND |
| 7 | 4 | CAN_H |
| 8 | 6 | TBC_PWR_out |
| 9 | 8 | ECU_PWR (12 V board net) |
| – | 10 | not used |

CAN_L (1/2) and CAN_H (4/7) are connected on the board to loop the bus through.

**Pin numbering:** J1 is numbered like the IDC socket 61201023021: pin 1 and
all odd pins are in the upper row (away from the PCB, pin tips away from the
body of J1), the even pins in the lower row. Pin 1 is at the end towards J3
(silkscreen line next to the pad), pin 10 at the end towards U1 ("cut"). The Würth datasheet of 610110249121 numbers
the two rows the other way round (pin 1 in the lower row); with that numbering
every position of the IDC socket meets the neighbour pin of the other row
(1↔2, 3↔4, ...). The footprint therefore deviates from the datasheet on
purpose (since Rev B).

**Polarisation:** J1 has no shroud (an 8 mm high part is the maximum under
the cover, a box header with IDC socket would be too high). To prevent the
IDC socket from being plugged in turned by 180°, cut off pin 10 of J1 (lower
row, end towards U1, marked "cut" on the silkscreen) and close position 10
of the IDC socket with a coding plug. Pins 9 and 10 are not used. Plugged in
turned, ECU_PWR (12 V) would end up on CAN_L and the board GND would stay
open.

## Mechanics

- All parts on the top side (SMT only), nothing on the bottom side
- Stack height: cover 14 mm − display board 1.5 mm − M2 standoffs 3 mm −
  addon board 1.5 mm ≈ 8 mm free above the addon board
- Fixing on the 58 × 46 mm grid of the display board standoffs S1–S4
  (H1 = S1, H2 = S4, H3 = S2, H4 = S3): SMD steel spacers Würth WA-SMST
  9774025943R (L 2.5 mm, through hole 2.25 mm), land pattern from the
  datasheet, but the GND pad on top is a copper ring 3.5-5.3 mm: 0.25 mm without
  copper around the 3.0 mm **non-plated** hole for the Ø 2.8 × 1.4 mm collar of
  the spacer, so the hole is clearly unplated in the JLC order.
- Screws **M2×6**, without washer: spacer 2.5 mm + PCB 1.6 mm leaves 1.9 mm
  thread engagement in the 2.5 mm deep blind thread of S1–S4. M2×8 would
  bottom out.
- Notches for CN5 (pin header), the 100 µF capacitor next to S4 and the
  CR1220 RTC holder of the display board

### FPC3 (J2)

| Pin | Signal |
|---|---|
| 1, 2 | GND |
| 7 | CAN_RXD (GPIO5) |
| 8 | CAN_TXD (GPIO4) |
| 9 | CAN_NEN (GPIO3, 10k pull-down: transceiver active by default) |
| 10 | LED_DATA (GPIO2) -> R11 33 R -> J4 pin 3 |
| 13, 14 | +3V3 (VDDA, transceiver VIO) |

FFC: 14 pin, 0.5 mm pitch, **type B (contacts on opposite sides)**.
The cable leaves FPC3 towards the board edge, makes one 180° turn and enters
J2 from the edge of the addon board. Both connectors are bottom-contact ZIF
with the same orientation (opening towards the edge, pin 1 on the right
side seen from the back of the display, next to the TF card), so pin 1
connects to pin 1. A type A cable would have its contacts facing up at J2;
turning it over to make it fit reverses the pin order and swaps GND (1/2)
and 3V3 (13/14).

## Keypad backlight (J4)

| J4 | Signal |
|---|---|
| 1 | +5V (In2 plane) |
| 2 | GND |
| 3 | LED data: GPIO2 (FPC3 pin 10) through R11 33 R |

J4 sits at the bottom notch of the board, the opening points into the notch.
GPIO2 is in the 3.3 V domain (VDDPST_1). GPIO45-48 on FPC3 were not used: they are
supplied from ESP_LDO_VO4 like the SD card and can be switched to 1.8 V.
The level shifter to 5 V is on the keypad. Six GND stitching vias under J4 / R11
were removed, the board text was moved up and reads "Rev 2b". Boards with the
corrected J1 (rows swapped, see above) read "Rev 2b-B".

## Termination

ISO 11783-2 ECU Type I WEAK: split termination 750 Ω + 750 Ω with 47 nF to GND.

## TBC power output and R8

Like the BASIC-Terminal, the board supplies power for the terminating bias
circuits (TBC) on D-Sub pin 8 (TBC_PWR_out): board net minus about 0.4 V
(Schottky diode D4), limited by PTC F2 (0.14 A). Some harnesses do not start
without it.

**R8 (0 Ω, TBC_GND to GND) is not fitted (DNP) by default.** This keeps
TBC_GND isolated, which is the compatible default. If a harness needs a
TBC_GND return for its terminator, fit R8 with a 0 Ω resistor (0603).

## Power

- 12 V board net only (ECU_PWR), fuse F1 1 A slow
- Bidirectional TVS Würth 824551241 (SMDJ24CA), clamping ≤ 38.9 V
- Reverse polarity protection: dual P-MOSFET Vishay Si4948BEY (SO-8), both
  halves in parallel, 15 V gate zener. Drop-in for the KiCad symbol
  DMP6050SSD (same SO-8 pinout S1 G1 S2 G2 D2 D2 D1 D1), which is used as
  the schematic symbol.
- Buck converter Würth MagI³C 171030601: 5 V / 3 A for the transceiver and the display board

## Test points

SMD pads (1.5 mm), labelled with the net name on the silkscreen:

| TP | Net | Position |
|---|---|---|
| TP1 | +5V | next to J3 |
| TP2 | GND | next to J3 |
| TP3 | CAN_H | between D1 and J1 |
| TP4 | CAN_L | between D1 and J1 |
| TP5 | VIN_PROT (12 V after fuse and reverse polarity protection) | right of C13, below L2 |

## PCB

66 × 54 mm, 1.6 mm, 6 layers:

| Layer | Use |
|---|---|
| F.Cu | all parts and signals, GND pour, local pours for VIN_PROT, VIN_BUCK and +5V |
| In1.Cu | GND plane |
| In2.Cu | +5V plane |
| In3.Cu | GND plane (also balances the copper of In2) |
| In4.Cu | GND plane |
| B.Cu | GND plane, one short signal (CAN_NEN) |

- Vias 0.5 mm (two in the GND pad of J1: 0.6 mm) / 0.3 mm drill (a 0.2 mm drill costs extra at JLCPCB). Many vias are placed in SMD pads (GND and
  +5V pads, 77 thermal vias under the exposed pad of U2), so the vias
  **must be epoxy filled and capped** (via-in-pad). Without this, solder
  is drawn into the holes during reflow.
- GND stitching vias on a 4 mm grid connect all GND layers.
- Pours connect solid to SMD pads and to the spacer pads H1–H4 (reflow
  soldering, a hand soldering iron will not heat them).
- Net classes: Power 0.8 mm (12 V path and +5V), CAN 0.3 mm, Default 0.25 mm.

## Manufacturing

The current Gerber and drill files are in the zip
`production/JC8012P4A1C_I_W_Y_CAN_2b_gerber.zip` (ready for upload), the BOM
in `production/JC8012P4A1C_I_W_Y_CAN_2b_bom.csv`. Make them again after changes
to the board: in KiCad PCB editor → File → Fabrication Outputs → Gerbers and
Drill Files, or from the command line:

```sh
kicad-cli pcb export gerbers -o production/gerber -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask --no-x2 --no-netlist --check-zones JC8012P4A1C_I_W_Y_CAN_2b.kicad_pcb
kicad-cli pcb export drill -o production/gerber/ --format excellon --excellon-units mm --excellon-separate-th JC8012P4A1C_I_W_Y_CAN_2b.kicad_pcb
```

Zip the content of `production/gerber` (the folder itself is not in the
repository) to `production/JC8012P4A1C_I_W_Y_CAN_2b_gerber.zip` and upload it (e.g. JLCPCB:
6 layers, 1.6 mm, via covering "Epoxy Filled & Capped").

Interactive HTML BOM:

```sh
python generate_interactive_bom.py --no-browser --dest-dir production --name-format "%f_ibom" --include-tracks --include-nets --highlight-pin1 all --checkboxes "Gelötet,Kontrolliert" --mark-when-checked "Gelötet" --show-fields "Value,Footprint,MPN" --group-fields "Value,Footprint,MPN" --extra-fields "MPN" --dnp-field kicad_dnp --bom-view left-right --layer-view F --show-fabrication JC8012P4A1C_I_W_Y_CAN_2b.kicad_pcb
```

BOM export:

```sh
kicad-cli sch export bom -o production/JC8012P4A1C_I_W_Y_CAN_2b_bom.csv --fields "Reference,QUANTITY,Value,Manufacturer,MPN,Footprint,DNP" --labels "Reference,Qty,Value,Manufacturer,MPN,Footprint,DNP" --group-by "Value,Footprint,MPN,Manufacturer,DNP" JC8012P4A1C_I_W_Y_CAN_2b.kicad_sch
```
