# Concept: keypad on FPC3, CAN board on FPC4

Status: **concept, not designed yet.** It needs a new CAN board and a new keypad
PCB. Nothing of the current boards (`pcbs/can_power*`, `pcbs/keypad*`) changes.

## Idea

Today the CAN board hangs on FPC3 "EXTEND1" and the keypad on FPC4 "EXTEND2"
(long FFC, about 250 mm). In the new layout the two are swapped:

- **Keypad → FPC3 "EXTEND1"**: key matrix **and** LED data on one FFC.
- **CAN board → FPC4 "EXTEND2"**: CAN only, 3 GPIOs spare (GPIO31-33; GPIO34 stays unused, strapping pin).
- The CAN board still supplies the 5 V for the keypad LEDs, but the cable is
  only **2 wires** (+5 V, GND). The LED data no longer runs through the CAN board.

## Pins of the display board

| Pin | FPC3 "EXTEND1" | FPC4 "EXTEND2" |
|---|---|---|
| 1, 2 | GND | GND |
| 3–5 | GPIO45, 46, 47 | not connected on the display board |
| 6 | GPIO48 | GPIO28 |
| 7, 8, 9 | GPIO5, 4, 3 | GPIO29, 30, 31 |
| 10 | GPIO2 | GPIO32 |
| 11, 12 | ES_I2C_SCL / SDA (bus of the audio codec) | GPIO33, GPIO34 |
| 13, 14 | VDDA (3.3 V) | VDDA (3.3 V) |

Voltage domains:

- GPIO2–5: VDDPST_1, fixed 3.3 V.
- GPIO45–48: VDDPST_5 from `ESP_LDO_VO4`, the same supply as the SD card. The
  firmware **can switch it to 1.8 V** (SD UHS-I).
- GPIO28–34: VDD_IO_4 ("VDDPST_4", pin 62) on ESP_3V3, **fixed 3.3 V** (display schematic and
  ESP32-P4 datasheet: GPIO24–38 on VDD_IO_4). GPIO32–34 have IE set after reset.
- GPIO34 is a strapping pin (JTAG source, only with eFuse). Leave it unused.

## Keypad on FPC3

| FPC3 pin | GPIO | Use |
|---|---|---|
| 1, 2 | GND | GND |
| 3 | GPIO45 | LED data → level shifter 74AHCT1G125 (next to GND, Würth ANO013) |
| 4, 5 | GPIO46, 47 | matrix outputs OUT1, OUT2 |
| 6 | GPIO48 | matrix input IN3 |
| 7, 8, 9 | GPIO5, 4, 3 | matrix inputs IN0, IN1, IN2 |
| 10 | GPIO2 | matrix output OUT0 |
| 11, 12 | I²C of the audio codec | **not connected** |
| 13, 14 | VDDA | not used |

- Matrix 3 × 4 with one Schottky diode per key as before, inputs with the
  internal pull-down, `active_level = 1`.
- **Outputs on the 1.8 V capable domain, inputs mainly on 3.3 V:** if VO4 is
  switched to 1.8 V, the outputs only reach about 1.5 V behind the diode, the
  keys do not react, but nothing is overdriven. The other way round (3.3 V
  outputs on 1.8 V inputs) is not allowed. IN3 (GPIO48) is in the same domain
  as the outputs.
- Firmware rule: **VO4 must be switched on at 3.3 V before the matrix is
  scanned.** ESP_LDO_VO4 (VDDPST_5, GPIO39-48) is off after reset and is only
  enabled by software (LDO channel 4, e.g. `esp_ldo_acquire_channel()` with 3300
  mV), also when the SD card is not used. Keep it at 3.3 V: SD card without
  UHS-I (1.8 V switching).
- **LED data on GPIO45** (pin 3, next to GND on pin 2, Würth ANO013): the 74AHCT1G125
  needs V_IH ≥ 2.0 V, so VO4 must be at 3.3 V (as for the matrix). R1 100k pull-down
  and C3 220 pF at the input.
- 5 V for the LEDs: 2 pin cable from the CAN board. VDDA is not meant for the
  LED current and is only 3.3 V (2121 need at least 4.2 V).

```c
keyboard_btn_config_t cfg = {
    .output_gpios = (int[]){2, 46, 47},        // OUT0, OUT1, OUT2
    .output_gpio_num = 3,
    .input_gpios = (int[]){5, 4, 3, 48},       // IN0, IN1, IN2, IN3
    .input_gpio_num = 4,
    .active_level = 1,
    // rest as on the current keypad
};
// LED chain (RMT): GPIO45
```

### Alternative: key scanner on I²C

TCA8418 (or similar) on ES_I2C (pins 11/12), interrupt on GPIO2. Avoids the
1.8 V topic and frees most pins, but adds a part, shares the bus with the audio
codec (address to be checked) and the LED data would need another pin. Not
preferred.

## CAN board on FPC4

| FPC4 pin | GPIO | Use |
|---|---|---|
| 1, 2 | GND | GND |
| 6 | GPIO28 | CAN_RXD |
| 7 | GPIO29 | CAN_TXD |
| 8 | GPIO30 | CAN_NEN (10k pull-down, transceiver active by default) |
| 9, 10, 11 | GPIO31, 32, 33 | spare (test pads) |
| 12 | GPIO34 | not connected (strapping pin) |
| 13, 14 | VDDA | transceiver VIO |

The rest of the CAN board (D-Sub/J1 with the Rev B pinout, termination, TBC,
12 V → 5 V buck converter, 5 V to CN2 of the display board) stays as it is.
New: a 2 pin 5 V socket for the keypad (instead of J4 with LED data and R11).

## Position of FPC3 and FPC4 (photo of the test assembly, 2026-11-29)

Seen from the back, keypad chamber at the bottom:

- Both connectors are on the **same edge** of the display board (the edge with
  the TF card), both open towards that edge, same orientation.
- From the USB side down: FPC with the orange flex, **FPC4 "EXTEND2"**, TF card,
  **FPC3 "EXTEND1"**.
- FPC4 is next to the upper left screw of the CAN board, FPC3 next to the lower
  left screw (today J2 of the CAN board sits there, the FFC makes the 180° loop
  over the board edge).
- **Distance FPC3 ↔ FPC4: 45 mm** (measured). FPC3 is the one closer to the
  cable slot of the keypad chamber.

Consequences:

- **Keypad FFC about 45 mm shorter.**
- New CAN board: J2 moves from the lower left to the **upper left** corner,
  next to FPC4. Same orientation as today, so the same short 180° loop and the
  same FFC type B (pin 1 to pin 1).
- **J2 flush with the board edge** facing the display connectors (today it sits
  about 20 mm inside, at y = 125). The loop gets shorter, so the next shorter
  standard FFC fits instead of the 50 mm 687714050002.
- **J2 in line with FPC4**: measured with a folding rule along the display edge,
  FPC4 centre is **8.6 mm left of the upper right spacer H2** (x = 162), i.e.
  **x = 153.4** in CAN board coordinates (check: FPC3 = 153.4 - 45 = 108.4, today
  J2 at 112.75 sits about 4 mm beside it, as seen in the photo).
- J2 (courtyard 14.4 mm wide) centred at 153.4 would touch the H2 land
  (x 159.07 .. 164.93). **J2 centre at x = 151.5** (1.9 mm left of the ideal
  line, the 8 mm FFC takes it in the loop), opening to the top edge (y = 100),
  flush with the edge.
- U2 (buck converter, today x 141.7 .. 152.4, y 103.3 .. 117.6) is in the way
  and moves.

## J1 on the keypad: under the cable slot, no 90° fold

Today J1 sits at the top end of the keypad (y = 30, opening towards the top
edge). The FFC comes through the cable slot on the long edge next to the
display and has to be folded by 90° to reach J1.

New: J1 on the back, **turned by 90°, opening towards the long edge next to the
display** (x = 126 in the PCB coordinates of `pcbs/keypad`), directly in line
with the cable slot. The FFC runs straight from the slot into J1.

- Position along the keypad: in line with the cable slot. On the printed frame
  the slot is an open groove in the partition (open to the back, the FFC is
  laid in from behind). **Groove 12 mm wide at the bottom** (measured), the
  14 pin FFC is about 8 mm wide. Measured on the printed frame over the outer
  edges: 34.35 mm, groove 15 mm wide at the top, 109.35 mm on the other side
  (34.35 + 15 + 109.35 = 158.7 mm = frame height, check OK).
  **Groove middle 41.85 mm from the outer edge = frame y 37.5**. The pocket
  starts 4.05 mm inside the outer edge, the PCB another 0.3 mm:
  **J1 centre at y = 62.5** in keypad coordinates (today y = 30, it moves 32.5 mm).
- Checked in the updated `mechanics/frame_keypad.step` (#12): groove in the back
  face (z = 0 .. 1.5, under the back plate), at z = 1 from y = 31.2 to 44.0, middle
  y = 37.6 (frame coordinates), running from the display cavity over the
  partition into the keypad chamber. Matches the measurement.
- FFC path: from FPC3 flat in the groove under the back plate, over the edge of
  the chamber down (z 1.5 → 17.6) to the back of the keypad PCB, flat into J1.
  Only bends over edges, no fold in the plane.
- The PCB rests on the partition shoulder along the long edge (frame x 124 ..
  126.9, up to z = 17.6); the chamber is free from frame x 126.9 = PCB x 128.7
  (frame x = PCB x - 1.8). **J1 body from PCB x ≥ about 129.2** (opening at the
  display side), about 6.3 mm deep. Plenty of height (about 16 mm behind the PCB).
- Front side there: key S8 (y = 66.16) and the gap to S7 (y = 43.6). J1 is on
  the back, only the routing has to go around the key pads.

## 5 V for the keypad (Franz)

No third pin is needed any more (LED data on the FFC), so the keypad gets the
**same 4 pin socket as the 5 V of the display**: Würth WR-WTB 653104131822 with
the same pinout as J3 (1 = +5V, 2/3 not connected, 4 = GND), on the CAN board
and on the keypad. Cable: housing 653004113322 on both ends, only positions 1
and 4 fitted, same pre-crimped wires as the 5 V cable of the display, only the
length differs.

- Fewer different parts: the 3 pin header 653103131822 and housing 653003113322 drop out.
- Pins 2/3 stay free on purpose: plugged into CN2 of the display by mistake, the
  cable still only carries 5 V/GND (CN2 pins 2/3 are UART0, they must not get 5 V or GND).
- Path (Franz): through the **same groove** as the keypad FFC, the socket on the
  keypad next to J1. Groove at the chamber end about PCB y = 56 .. 68.8 (12.8 mm
  at z = 1), FFC 8 mm centred on J1 (y = 58.5 .. 66.5): the two wires lie beside
  the FFC (about 2.3 mm free on each side) or on it (FFC 0.3 + wire about 1 mm
  < 1.5 mm groove depth). Wire diameter of the pre-crimped WR-WTB wires to be checked.
- Socket on the CAN board: J3 (display 5 V) stays where it is. A socket mirrored
  to J3 on the left edge does not fit: the notch there (y 127 .. 141, 4.5 mm)
  keeps the 2 x 3 pin header of the display board free, and H3 is right below.
  Proposal: keypad socket at the **top edge, left part** (about x = 121, opening
  to the edge, between H1 and the new J2 at x = 151.5). The cable then leaves
  the CAN board on the FPC side, next to the keypad FFC from FPC3 (x = 108.4),
  and both run together to the groove.
- Socket on the keypad beside J1 (beyond y = 69.7, e.g. y ≈ 75), opening to the
  display side like J1, so both cables come straight out of the groove.
- Current: check the contact rating of WR-WTB 1.25 mm in the datasheet; all 18
  LEDs at full white can exceed 1 A, the firmware limits the brightness anyway.

## USB to the outside (camera, updates)

Proposal of the session that measured the camera PoCs (2026-11-15, repo
JC8012P4A1C_I_W_Y_Compositor_PoC), agreed with Franz:

| Socket outside | Source on the display board | Use |
|---|---|---|
| USB-C "Service/Update" | UART USB-C (CH340) | flashing and log, auto-reset via DTR/RTS |
| USB-A "Camera HS" | USB 2.0 HS OTG (own HS PHY) | 2 HS webcams over a HS hub measured, 640x480 MJPEG 24-30 fps |
| USB-A "Camera FS" | "Full Speed USB" (FS PHY 0, GPIO24/25), switched from USB-Serial-JTAG to host in firmware | FS cameras (they do not work behind the HS hub: no transaction translator in the esp-usb host) |

- Do not use FS PHY 1 (GPIO26/27): GPIO27 is the LCD reset.
- USB-JTAG is gone then, updates run over the UART socket.
- Service socket: CC1/CC2 5.1 kΩ to GND, ESD at D+/D-. Make the auto-reset
  switchable in the field (jumper or solder bridge in RTS/EN), opening the
  serial port can reset the P4.
- VBUS of both USB-A: current limited load switch each (TPS2051/AP2552 class,
  1-1.5 A), fault output to a spare GPIO (FPC4 has GPIO31-33 left), fed from the
  5 V regulator of the CAN board, **not** from `USB5V_IN` of the display board.
  Webcam about 150-300 mA, hub with 2 cameras up to about 700 mA.
- **Back feeding:** all VBUS pins of the three USB-C sockets of the display
  board sit directly on `USB5V_IN`, without switch or current limit (CC 5.1 kΩ,
  wired as sink). CN2 pin 1 (VIN) reaches `USB5V_IN` through Q1 AO3401 (P-FET,
  gate to GND, conducts both ways) and TVS D8. **This already applies to today's
  board:** the 5 V regulator of the CAN board (J3 → CN2) and a PC on a USB-C
  socket are in parallel. (Read from the schematic; check with a multimeter:
  only a PC on USB-C, 5 V on CN2 pin 1?)
- **Internal cables without VBUS:** the internal cables from the board sockets
  carry only D+/D- and GND. The outer camera sockets get VBUS only from the load
  switches on the carrier board (a short at a camera no longer reaches
  `USB5V_IN`). The service socket gets no VBUS at all: the CH340 runs from
  VCC3V3 of the board. CC1/CC2 5.1 kΩ to GND at the outer USB-C anyway, plus ESD
  at D+/D- (the board has none at the CH340 socket; HS and FS have D9-D12).
  The display board is then powered only through CN2.
- CN2 also carries UART0 (pin 2 TX0 via R56, pin 3 RX0 via R57, R58 47k to GND),
  the same UART0 as the CH340, whose TXD drives UART0_RXD all the time. Leave
  J3 pins 2/3 open (as today).
- HS layout: 90 Ω differential, short, no stubs, low capacitance ESD.
- Vehicle: USB-A with locking / strain relief. Safety relevant cameras (reversing)
  wired; USB camera latency measured 70-100 ms.

Mechanics (this session): only about 8 mm above the CAN board and the board sits
in the middle of the display, far from any wall. USB sockets on the board would
not be reachable. Plan: the HS, FS and UART signals leave the display board only
at its USB-C sockets (confirmed from the schematic: USB1 "USB-TTL" CH340, USB2
"Full Speed" GPIO24/25, USB3 "High speed"), so short internal USB-C cables
(≤ 15-20 cm for HS, 90 Ω pair without stubs, ESD < 1 pF) with
angled plugs go from there to the carrier board (load switches, ESD, VBUS
decoupling), and from there to **panel sockets with locking in the back plate**
(FR4 1.6 mm, suits panel sockets) or the frame. Part numbers: Franz chooses
(Würth).

### Simple variant: ready-made adapter cables clamped in the frame (Franz)

- 3 x the same short cable USB-C plug → USB-A socket (camera HS, camera FS,
  service), decided 2026-12-07: one cable type, one pocket geometry three times,
  one part number. Supersedes the separate USB-C → USB-C cable for the service
  socket.
- Service with a USB-C PC cable: short adapter USB-A plug → USB-C socket, plugged
  into the service socket. Plug it in only for service (it levers on the socket
  and gets lost), do not leave it in; alternatively a short cable USB-A plug →
  USB-C plug in the service kit. Such adapters are not allowed by the USB-C
  specification but work for data and flashing.
- The three USB-A sockets look the same but are not: two are USB hosts (cameras),
  the service socket is the CH340 device port. Label them on the frame, e.g.
  "CAM HS", "CAM FS", "SERVICE" (a stick or camera in SERVICE simply does not
  work; a PC with an A-A cable in a camera socket puts two hosts with VBUS
  against each other).
- Spacing: side by side in width direction, **pitch 24 mm** (18 mm head + 6 mm
  web). The plugs from outside set the pitch, not the sockets: overmoulded USB-A
  plugs of camera cables are 15-18 mm wide, some up to about 20 mm; below 22 mm
  pitch a fat plug blocks the next socket. Stacking in thickness does not fit the
  18 mm frame depth. 3 sockets: 2 x 24 + 18 = **66 mm** of wall plus distance to
  the frame corners. Lying flat (10.5 mm thick) they fit into the 18 mm deep
  frame. Inside each cable needs 42 mm socket + cable with bend radius + 37.7 mm
  USB-C plug: check against the display for the chosen wall.
- Pocket: socket face flush with the outer wall (any wall in front of it reduces
  the insertion depth of the plug). Retention by a rib in the pocket that
  engages the circumferential groove of the socket body (z = 10-12 from the
  face, section A-A 17.4 x 9.9 mm): holds against pulling out and pushing in; the
  step at the end of the head (z = 15) also takes the plugging force.
- **Done (2026-12-22):** the pockets in `mechanics/frame_keypad.step` / `.stl` / `.f3d`
  define the position of the three USB-A sockets exactly. The sockets are glued into
  the pockets with **UHU POLYMAX** (test assembly).
- The socket ends are clamped in a pocket in the back face of the frame wall,
  the back plate closes the pocket (like the FFC groove). No electronics needed.
- Plug end at the display board: angled (90°) if the space to the wall is too
  short for a straight plug with its strain relief.
- Test assembly 2026-12-22: three straight USB-C plugs in the display board, cables
  looped and tied to the frame with cable ties. With the ribs of the display cover
  removed (see `pcbs/can_power_v3/README.md`, display cover) the plugs stay in while
  the cover is mounted.
- Pocket only for one specific cable (overmoulded bodies differ): buy it first,
  measure, then model. Plugging forces go into the pocket, not the cable.
- Caveats (the cables pass VBUS through): cameras hang on `USB5V_IN` without
  current limit (a short at a camera pulls down the display supply), and a PC on
  the service socket back-feeds against the 5 V regulator (the A → C adapter
  changes nothing about that). Rule: connect the PC only with the 12 V off, or
  later add the carrier board electronics.
- HS: cable rated USB 2.0 HS, as short as possible (≤ 20 cm).
- Supplier drawings of the candidate cable (in `mechanics/docs/usb_cable/`):
  - [`usb_c_plug.jpg`](../mechanics/docs/usb_cable/usb_c_plug.jpg): USB-C plug, straight,
    37.7 mm long, body 11.9 mm high, plug 6.5 ± 0.3 mm, 6.4 mm wide max.
  - [`usb_a_socket.jpg`](../mechanics/docs/usb_cable/usb_a_socket.jpg): USB-A socket
    (SS logo), overmoulded, 42 mm long incl. strain relief (30 mm body), 18.0 x
    10.5 mm at the face, section 17.4 x 9.9 mm, cable OD 4.2 mm.
  - CAD model of the USB-A socket for the frame pocket:
    [`mechanics/usb_cable/usb_a_socket.step`](../mechanics/usb_cable/usb_a_socket.step)
    (script `make_usb_a_socket.py`, preview [`usb_a_socket_model.png`](../mechanics/docs/usb_cable/usb_a_socket_model.png),
    face at z = 0, cable along +z). Modelled to the supplier drawing (18.0 × 10.5 mm
    head with 2×R40 barrel sides, 4×R1.50 corners and R0.50 front fillet, curved
    R30/R32 circumferential groove 17.4 × 9.9 mm / 4×R1.20 in Section A-A, smooth
    taper from z = 15 to 30 mm, 7 × 13 × 0.5 mm oval recesses with 0.2 mm embossed
    SuperSpeed USB logo on +y, 10.0 → 9.16 mm tapered strain relief with 3 keyhole
    flex-slots R0.75 / 6° / R0.30, and USB 3.0 Std-A receptacle with flared lips,
    blue tongue and contacts). Check against the real cable before modelling the pocket.

## Open points

1. ~~Voltage of GPIO28–33~~: 3.3 V (VDD_IO_4), confirmed from the schematic.
2. ~~Position of FPC4~~: measured, J2 centre at x = 151.5 (see above).
3. ~~Keypad FFC path~~: groove in the back face, checked in the frame model (see above).
4. ~~Path of the 2 wire 5 V cable~~: through the same groove as the FFC (see "5 V for the keypad").
5. Firmware: new pins for CAN, keypad and RMT, SD card at 3.3 V.
6. USB cables: pockets in the frame and their position (top wall near the USB
   ports or bottom wall next to the D-Sub) when the cables are there (measure first).
