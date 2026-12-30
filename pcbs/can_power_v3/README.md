# JC8012P4A1C CAN & Power Board v3

ISOBUS / CAN interface (250 kbit/s) for the Guition JC8012P4A1C (ESP32-P4, 10.1")
display, used by [espVT](https://github.com/Meisterschulen-am-Ostbahnhof-Munchen/espVT).
The board is mounted on the back of the display board and powered from the 12 V
board net. It also supplies 5 V to the display board.

KiCad 10 project. Project-local libraries are in `lib/`.

Third generation, made from the CAN board Rev B (removed, see git history) after
[../../concepts/connector_swap.md](../../concepts/connector_swap.md): the CAN
board moves from FPC3 to **FPC4 "EXTEND2"** (the keypad takes FPC3), J2 sits at
the top edge in line with FPC4, and **J4** supplies 5 V to the keypad
`../keypad_v3`. Silkscreen "Rev v3  2026-12".

**Status: tested on the test assembly (2026-12-22), works.**

| front (parts) | back |
|---|---|
| ![front (parts)](docs/board_3d_iso.png) | ![back](docs/board_3d_iso_back.png) |

Top view: [docs/board_3d_top.png](docs/board_3d_top.png)

## Connections

| Connector | Part | Purpose |
|---|---|---|
| J1 | Würth WR-PHD 610110249121 (2×5 pin header, SMT, right angled) | ribbon cable to IDC D-Sub 9 female Würth 618009221923 |
| J2 | Würth WR-FPC 68711414522 (14 pin, 0.5 mm) | FFC to FPC4 "EXTEND2" of the display board |
| J3 | Würth WR-WTB 653104131822 (4 pin, 1.25 mm) | 5 V to CN2 of the display board |
| J4 | Würth WR-WTB 653104131822 (4 pin, 1.25 mm) | 5 V to the keypad (`../keypad_v3`) |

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

The ribbon cable can be **extremely short**: J1 sits right next to the frame wall with the
D-Sub, **40-50 mm** of cable between IDC socket and D-Sub are enough (test assembly 2026-12-22,
red wire = pin 1 at the top of the socket, plugged straight onto the corrected J1).

![Ribbon cable J1 to the D-Sub on the test assembly](docs/ribbon_j1_dsub.jpg)

**Pin numbering:** J1 is numbered like the IDC socket 61201023021: pin 1 and
all odd pins are in the upper row (away from the PCB, pin tips away from the
body of J1), the even pins in the lower row. Pin 1 is at the end towards J3
(silkscreen line next to the pad), pin 10 at the end towards U1 ("cut"). The Würth datasheet of 610110249121 numbers
the two rows the other way round (pin 1 in the lower row); with that numbering
every position of the IDC socket meets the neighbour pin of the other row
(1↔2, 3↔4, ...). The footprint therefore deviates from the datasheet on
purpose (since can_power Rev B).

**Polarisation:** J1 has no shroud (an 8 mm high part is the maximum under
the cover, a box header with IDC socket would be too high). To prevent the
IDC socket from being plugged in turned by 180°, cut off pin 10 of J1 (lower
row, end towards U1, marked "cut" on the silkscreen) and close position 10
of the IDC socket with a coding plug. Pins 9 and 10 are not used. Plugged in
turned, ECU_PWR (12 V) would end up on CAN_L and the board GND would stay
open.

## Mechanics

### Modifications of the display cover (test assembly 2026-12-22)

The display cover (black plastic cover over the display board) has to be modified
for the CAN board v3:

1. **One cutout** in the edge of the cover above J1, so the IDC socket and the
   ribbon cable to the D-Sub pass (two saw cuts through the side wall of the cover, as deep as the side wall
   is high, i.e. down to the top wall; then bend the tab between them off at the fold
   between side wall and top wall, the edge is the predetermined breaking point; deburr).
2. **Remove all ribs (Stege)**, both on the inside of the cover and on the outer
   edge of the housing (pinch them off flush with side cutters).
   **Keep the 4 latches (Nasen)** that hold the cover on the housing, do not pinch
   them off.

With the ribs gone, the cover goes on **with the USB-C cables plugged in** (the three
USB-C plugs of the display board stay in while the cover is mounted):

![cover mounted with the USB-C cables plugged in](docs/cover_usb_plugged.jpg)

Cutout: depth = full height of the side wall (see 1.). Position on the long side of the cover that
faces the D-Sub, measured on the test assembly with a folding rule (2026-12-30, about ±1 mm):

| measured from the end of the cover with the USB-C cables | mm |
|---|---|
| first saw cut | 62 |
| second saw cut | 82 |
| **width of the cutout** | **20** |
| rest up to the other end of the cover (speaker side), for checking | about 54 |

![position of the cutout, folding rule at the USB-C end of the cover](docs/cover_cutout_ruler.jpg)

| cutout above J1 / IDC socket | edge of the cover, outside |
|---|---|
| ![cutout](docs/cover_cutout.jpg) | ![edge outside](docs/cover_edge_outside.jpg) |

| inside, ribs pinched off | fitting the cover |
|---|---|
| ![inside](docs/cover_inside_ribs_removed.jpg) | ![fitting](docs/cover_fitting.jpg) |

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

### FPC4 (J2)

| Pin | Signal |
|---|---|
| 1, 2 | GND |
| 3–5 | not connected on the display board |
| 6 | CAN_RXD (GPIO28) |
| 7 | CAN_TXD (GPIO29) |
| 8 | CAN_NEN (GPIO30, 10k pull-down: transceiver active by default) |
| 9–11 | GPIO31–33, not used (spare) |
| 12 | GPIO34, not connected (strapping pin) |
| 13, 14 | +3V3 (VDDA, transceiver VIO) |

GPIO28–34 are on VDD_IO_4 (ESP_3V3), fixed 3.3 V. Firmware: TWAI TX = GPIO29,
RX = GPIO28, transceiver enable (low active NEN) = GPIO30.

J2 sits flush with the top edge (the edge towards FPC3/FPC4 of the display
board), centre x = 151.5 in board coordinates, about 1.9 mm left of the line of
FPC4 (153.4, measured on the test assembly) to keep clear of the H2 land. The
8 mm wide FFC takes the offset in its loop.

FFC: 14 pin, 0.5 mm pitch, **type B (contacts on opposite sides)**, same
orientation as before (both connectors bottom-contact ZIF, opening towards the
edge), so pin 1 connects to pin 1. **Würth 687714050002, 50 mm, type 2 (contacts on
opposite sides)**: tried on the real part (2026-12-22), fits well.

![FFC 687714050002 from J2 to FPC4 "EXTEND2" on the test assembly](docs/ffc_j2_fpc4.jpg)

### J4: 5 V to the keypad

| J4 | Signal |
|---|---|
| 1 | +5V (In2 plane) |
| 2, 3 | not connected |
| 4 | GND |

Same part and pinout as J3, cable with housing 653004113322 on both ends, only
positions 1 and 4 fitted. Pins 2/3 stay free on purpose: plugged into CN2 of
the display by mistake, the cable still only carries 5 V / GND (CN2 pins 2/3
are UART0). J4 sits at the left edge (centre y = 113.5, opening to the edge,
mirror image of J3), on the side of the keypad chamber.

### Back feeding over USB

CN2 pin 1 reaches `USB5V_IN` of the display board through a P-MOSFET that
conducts both ways, and all VBUS pins of the display USB-C sockets sit directly
on `USB5V_IN`. A PC on a USB-C socket and the 5 V regulator of this board are
therefore in parallel. Connect a PC only with the 12 V off, or use a cable
without VBUS (see the concept for the USB plans).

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
- Buck converter Würth MagI³C 171030601: 5 V / 3 A for the transceiver, the display board and the keypad LEDs.
  Compared with Rev B the whole buck block (U2, C4, C5, C8, C9, C11, C12, C13,
  L2, R5-R7, R9, R10, C6, C7, TP5) sits 11.76 mm further left and 3 mm lower,
  U2 at (135.24 / 111.5): about 3.6 mm free between the courtyards of U2 and J2
  (left), so a soldering iron reaches the pins and tabs of J2. The block stops
  1 mm right of J4. C10 (220 µF output) stands next to C11 in the row C5/C11,
  + pad at the bottom like C11, at (151.08 / 119.22).

## Test points

SMD pads (1.5 mm), labelled with the net name on the silkscreen:

| TP | Net | Position |
|---|---|---|
| TP1 | +5V | next to J3 |
| TP2 | GND | next to J3 |
| TP3 | CAN_H | between D1 and J1 |
| TP4 | CAN_L | between D1 and J1 |
| TP5 | VIN_PROT (12 V after fuse and reverse polarity protection) | below L2, above F1 (121.0 / 126.9) |

## PCB

66 × 54 mm, 1.6 mm, 6 layers:

| Layer | Use |
|---|---|
| F.Cu | all parts and signals, GND pour, local pours for VIN_PROT, VIN_BUCK and +5V |
| In1.Cu | GND plane |
| In2.Cu | +5V plane |
| In3.Cu | GND plane (also balances the copper of In2) |
| In4.Cu | GND plane, signals J2 ↔ U1 (CAN_RXD, CAN_TXD, CAN_NEN, +3V3) |
| B.Cu | GND plane |

- Vias 0.5 mm (two in the GND pad of J1: 0.6 mm, J4: 0.6 / 0.3 mm) / 0.3 mm drill (a 0.2 mm drill costs extra at JLCPCB). Many vias are placed in SMD pads (GND and
  +5V pads, 77 thermal vias under the exposed pad of U2), so the vias
  **must be epoxy filled and capped** (via-in-pad). Without this, solder
  is drawn into the holes during reflow.
- GND stitching vias on a 4 mm grid connect all GND layers (some left out
  around J2, J4 and the moved buck converter).
- Pours connect solid to SMD pads and to the spacer pads H1–H4 (reflow
  soldering, a hand soldering iron will not heat them).
- Exception: the GND pads of J2 (pins 1, 2 and the two holding tabs) have
  thermal reliefs, so the fine FPC contacts can be reworked with a soldering iron.
- Net classes: Power 0.8 mm (12 V path and +5V), CAN 0.3 mm, Default 0.25 mm.

## Manufacturing

The current Gerber and drill files are in the zip
`production/JC8012P4A1C_I_W_Y_CAN_v3_gerber.zip` (ready for upload), the BOM
in `production/JC8012P4A1C_I_W_Y_CAN_v3_bom.csv`. Make them again after changes
to the board: in KiCad PCB editor → File → Fabrication Outputs → Gerbers and
Drill Files, or from the command line:

```sh
kicad-cli pcb export gerbers -o production/gerber -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask --no-x2 --no-netlist --check-zones JC8012P4A1C_I_W_Y_CAN_v3.kicad_pcb
kicad-cli pcb export drill -o production/gerber/ --format excellon --excellon-units mm --excellon-separate-th JC8012P4A1C_I_W_Y_CAN_v3.kicad_pcb
```

Zip the content of `production/gerber` (the folder itself is not in the
repository) to `production/JC8012P4A1C_I_W_Y_CAN_v3_gerber.zip` and upload it (e.g. JLCPCB:
6 layers, 1.6 mm, via covering "Epoxy Filled & Capped").

Interactive HTML BOM:

```sh
python generate_interactive_bom.py --no-browser --dest-dir production --name-format "%f_ibom" --include-tracks --include-nets --highlight-pin1 all --checkboxes "Gelötet,Kontrolliert" --mark-when-checked "Gelötet" --show-fields "Value,Footprint,MPN" --group-fields "Value,Footprint,MPN" --extra-fields "MPN" --dnp-field kicad_dnp --bom-view left-right --layer-view F --show-fabrication JC8012P4A1C_I_W_Y_CAN_v3.kicad_pcb
```

BOM export:

```sh
kicad-cli sch export bom -o production/JC8012P4A1C_I_W_Y_CAN_v3_bom.csv --fields "Reference,QUANTITY,Value,Manufacturer,MPN,Footprint,DNP" --labels "Reference,Qty,Value,Manufacturer,MPN,Footprint,DNP" --group-by "Value,Footprint,MPN,Manufacturer,DNP" JC8012P4A1C_I_W_Y_CAN_v3.kicad_sch
```

Interactive BOM: [production/JC8012P4A1C_I_W_Y_CAN_v3_ibom.html](production/JC8012P4A1C_I_W_Y_CAN_v3_ibom.html),
schematic: [docs/JC8012P4A1C_I_W_Y_CAN_v3_schematic.pdf](docs/JC8012P4A1C_I_W_Y_CAN_v3_schematic.pdf).

## Open points

- ~~FFC J2 ↔ FPC4~~: 687714050002 (50 mm, type 2) fits well on the real part.
- Check the position of J2 against FPC4 (photo measurement ±1 mm).
- Cable J4 ↔ keypad: length, path through the cable groove of the frame.
