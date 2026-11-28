# Concept: keypad on FPC3, CAN board on FPC4

Status: **concept, not designed yet.** It needs a new CAN board and a new keypad
PCB. Nothing of the current boards (`pcbs/can_power*`, `pcbs/keypad*`) changes.

## Idea

Today the CAN board hangs on FPC3 "EXTEND1" and the keypad on FPC4 "EXTEND2"
(long FFC, about 250 mm). In the new layout the two are swapped:

- **Keypad → FPC3 "EXTEND1"**: key matrix **and** LED data on one FFC.
- **CAN board → FPC4 "EXTEND2"**: CAN only, 4 GPIOs spare.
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
- GPIO28–34: **to be checked** in the schematic of the display board (must be 3.3 V for the CAN transceiver).
- GPIO34 is a strapping pin (JTAG source, only with eFuse). Leave it unused.

## Keypad on FPC3

| FPC3 pin | GPIO | Use |
|---|---|---|
| 1, 2 | GND | GND |
| 3, 4, 5 | GPIO45, 46, 47 | matrix outputs OUT0, OUT1, OUT2 |
| 6 | GPIO48 | matrix input IN3 |
| 7, 8, 9 | GPIO5, 4, 3 | matrix inputs IN0, IN1, IN2 |
| 10 | GPIO2 | LED data → level shifter 74AHCT1G125 on the keypad |
| 11, 12 | I²C of the audio codec | **not connected** |
| 13, 14 | VDDA | not used |

- Matrix 3 × 4 with one Schottky diode per key as before, inputs with the
  internal pull-down, `active_level = 1`.
- **Outputs on the 1.8 V capable domain, inputs mainly on 3.3 V:** if VO4 is
  switched to 1.8 V, the outputs only reach about 1.5 V behind the diode, the
  keys do not react, but nothing is overdriven. The other way round (3.3 V
  outputs on 1.8 V inputs) is not allowed. IN3 (GPIO48) is in the same domain
  as the outputs.
- Firmware rule: **SD card stays at 3.3 V** (no UHS-I). This is the ESP-IDF default.
- **LED data on GPIO2** (fixed 3.3 V): the 74AHCT1G125 needs V_IH ≥ 2.0 V, so
  GPIO48 would fail at 1.8 V. R1 100k pull-down at the input as on `keypad_2b`.
- 5 V for the LEDs: 2 pin cable from the CAN board. VDDA is not meant for the
  LED current and is only 3.3 V (2121 need at least 4.2 V).

```c
keyboard_btn_config_t cfg = {
    .output_gpios = (int[]){45, 46, 47},       // OUT0, OUT1, OUT2
    .output_gpio_num = 3,
    .input_gpios = (int[]){5, 4, 3, 48},       // IN0, IN1, IN2, IN3
    .input_gpio_num = 4,
    .active_level = 1,
    // rest as on the current keypad
};
// LED chain (RMT): GPIO2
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

## Open points

1. **Voltage of GPIO28–33**: confirm 3.3 V in the schematic of the display board.
2. **Position and orientation of FPC3 and FPC4** on the display board (photo or
   measurement): decides where the new CAN board can sit, its FFC length and
   the FFC type (contacts on the same or opposite sides), and the FFC length of
   the keypad.
3. Path of the keypad FFC from FPC3 into the keypad chamber (cable slot of the
   frame, `mechanics/`).
4. Path of the 2 wire 5 V cable.
5. Firmware: new pins for CAN, keypad and RMT, SD card at 3.3 V.
