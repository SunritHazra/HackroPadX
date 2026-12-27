---

Title: HackroPadX  
Author: Sunrit Hazra  
Description: A 3 by 3 MacroPad featuring Seeeduino XIAO SAMD21 devboard, with DM-OLED096-636 screen and a Rotary Encoder.
Created on: 27-12-2026
Updated on: 27-12-2026
Build Progress (%): 80%

---

# Day 1 — 12.12.2026: Soldering the Board, Testing Fitment & First Power Check

Today I started assembling the HackroPadX PCB.

I began by soldering the switches first just because snapping them in and soldering the pins is the most satisfying part of the build. After the switches were in place, I soldered the diodes one by one, followed by the rotary encoder, the Seeeduino XIAO RP2040, and finally the DM-OLED096-636 screen.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY1_SWITCHES_SOLDERED" />

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY1_DIODES_ENCODER" />

Once everything was on the board, I ran continuity checks across the joints with my multimeter and found quite a few cold solder joints. I went back and reflowed them until everything was properly connected.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY1_COMPLETED_PCB_FRONT" />

While checking the board, I noticed a big mistake from my routing—I had accidentally tied the 3V3 and 5V rails together, which I knew I would have to fix later on.

After soldering, I tried test-fitting the board into the case I had 3D modeled earlier, and discovered a bunch of issues with it:

- There was zero clearance built into the case, which makes the top part bulge out, and there is nothing actually holding it tight.
- The USB-C cutout was misaligned and too recessed—because I placed the Seeed XIAO too far inward on the PCB, the Type-C cable couldn't even reach the port through the hole. I really wish I had placed the XIAO a little further outward toward the board edge.

So far, the current case is basically useless, and I will have to remodel and reprint it properly in the future.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY1_CASE_FITMENT_ISSUE" />

Before wrapping up for the day, I plugged the bare board in to see if the screen would light up. Nothing came on, and that was all for the session.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY1_COMPLETED_PCB_BACK" />

**Total time spent: 2h 45m**

---

# Day 2 — 13.12.2026: Initial Firmware Setup & First Power-On

After soldering the components onto the PCB in the previous session, today was about flashing CircuitPython, setting up KMK, and seeing if HackroPadX would actually work.

First, I flashed CircuitPython 9.2.8 onto the Seeeduino XIAO RP2040 and downloaded the CircuitPython bundle to copy over the `kmk` firmware folder along with the `adafruit_ssd1306` library onto the `CIRCUITPY` drive.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY2_CIRCUITPYTHON_FLASH" />

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY2_CIRCUITPY_LIBRARIES" />

Then I opened Thonny and wrote the initial `code.py`:

- Added a fallback I2C scanner using `bitbangio.I2C` across both `(D4, D5)` and `(D5, D4)` and both addresses (`0x3C` and `0x3D`) so it would auto-detect the DM-OLED096-636 regardless of pin order.
- Set up the 3×3 key matrix with `col_pins = (D6, D7, D8)`, `row_pins = (D0, D1, D2)`, and `DiodeOrientation.COL2ROW`.
- Configured the rotary encoder on `(D9, D10, D3)` with `MediaKeys` and `Layers`.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY2_THONNY_CODE" />

When I plugged the board in, the OLED screen stayed completely black. Unlike a regular backlit LCD, the DM-OLED096-636 uses an SSD1315 controller and doesn't light up just by getting power—it has to receive initialization commands over I2C first. At this point, I wasn't sure if the screen was dead, if my I2C code wasn't reaching it, or if something was wrong on the board itself.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY2_BLANK_OLED" />

**Total time spent: 3h 40m**

---

# Day 3 — 27.12.2026: Hardware Debugging — Shorts, Pull-Ups, Dead Pins & Switch Matrix

Today was a long debugging session. Since the DM-OLED096-636 refused to light up, I went back and checked my schematic and PCB layout side by side with the physical board—and found two bad mistakes I had made during the design:

1. **5V, 3V3, and GND Shorted Together:** On the XIAO footprint (`U1`), both Pin 14 (`5V`) and Pin 12 (`3V3`) were labeled `VCC`, which tied the 5V USB rail directly to the 3.3V regulator output, with the `GND` symbol overlapping Pin 13 right beside it.
2. **Overvoltage on the OLED:** Because `VCC_IN` on the OLED was tied to that same `VCC` net, the 3.3V-only DM-OLED096-636 (rated for 1.65V–3.3V) was getting 5V instead of 3.3V, and there were no I2C pull-up resistors on `SDA` and `SCL`.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_SCHEMATIC_PCB" />

Measuring the OLED's `VCC_IN` pin with my multimeter showed 3.5V—not a dead short to ground, because the 5V and 3.3V rails were fighting each other and pulling the rail higher than 3.3V.

**Cutting the 5V Trace & Soldering 11.8 kΩ Pull-Ups**

Before doing anything else, I unplugged the board, took a sharp blade, and cut the copper trace coming off XIAO Pin 14 (`5V`) so the `5V` pad was completely isolated from `3V3` and the rest of the PCB. Using my multimeter in continuity mode, I confirmed that `5V` and `3V3` no longer beeped together.

Next, I needed 4.7 kΩ to 10 kΩ I2C pull-up resistors for `SDA` and `SCL`. I didn't have any 4.7 kΩ or 10 kΩ resistors on hand, so I used the closest pair I had: two 11.8 kΩ resistors. I soldered one between OLED `VCC_IN` and `SCL`, and the second between OLED `VCC_IN` and `SDA` on the back of the board. Checking with the multimeter in diode/continuity mode showed forward voltage drops (0.619V and 1.1V) with no beeps, confirming there were no solder bridges to `GND`.

**Hunting Down `No pull up found` & The `0x09`–`0x77` Ghost Scan**

When I switched from `bitbangio` to hardware `busio.I2C(board.SCL, board.SDA)` in Thonny and hit save, the Shell threw `RuntimeError: No pull up found on SDA or SCL; check your wiring`.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_NO_PULLUP_ERROR" />

Probing the pins with the multimeter showed 2.9V across `VCC_IN`, `SCL`, `SDA`, `D4`, and `D5`, meaning the 11.8 kΩ pull-ups were slightly too weak for CircuitPython's strict RP2040 hardware I2C rise-time check. I switched back to `bitbangio.I2C(board.D5, board.D4)` to bypass that check, which got past the pull-up error but gave `ValueError: No I2C device at address: 0x3c`.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_NO_DEVICE_0X3C" />

To check if the address was `0x3D` or if `SDA` and `SCL` were swapped, I ran a full bus scan on both pin orders. Instead of a single address, Thonny printed every single I2C address from `0x09` to `0x77`, which happens when `SDA` gets pulled LOW during transmission.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_GHOST_SCAN_0X09_0X77" />

I resoldered both 11.8 kΩ resistors to get rid of any cold solder joints. After resoldering, the OLED measured a clean 3.1V (3.11V on `D4` and `D5`) with no shorts on the multimeter, yet running the diagnostic script still gave the exact same `busio failed: No pull up found` and `0x09`–`0x77` ghost addresses.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_RESOLDERED_TEST" />

**Proving `D4` Was Dead & Testing `D3`**

Even though `D4` passed continuity to the OLED and measured 3.11V externally, I ran a 5-line `digitalio` input check in Python to see what the RP2040 chip itself was actually reading:

- `D4 (SDA)` read `False`
- `D5 (SCL)` read `True`

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_D4_FALSE_D5_TRUE" />

The earlier 5V/3V3 short had burned out `D4`'s internal digital input buffer inside the XIAO RP2040, leaving `D4` stuck at `False` internally even with 3.11V sitting on the outside pad.

To bypass the dead `D4` pin, I tested `D3` with internal pull-ups enabled—Thonny printed `D3 reads: True`. I disconnected `D4` and moved the OLED's `SDA` line over to `D3`, then ran `bitbangio.I2C(board.D5, board.D3)`. With `D4` out of the circuit, the `0x09`–`0x77` bus lockup disappeared completely and Thonny returned a clean `ValueError: No I2C device at address: 0x3c`.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_D3_TRUE_OLED_DEAD" />

That settled it: both XIAO pins (`D5` and `D3`) were working fine, and the DM-OLED096-636 display itself was dead from the earlier 5V overvoltage before I cut the trace.

**Moving On to the Switch Matrix (`SW1` & `SW2`)**

Instead of getting stuck on the dead OLED while waiting for a replacement, I removed all display code from `code.py` and loaded a minimal KMK test mapping `SW1` to Copy (`KC.LCTL(KC.C)`) and `SW2` to Paste (`KC.LCTL(KC.V)`) across `col_pins = (D6, D7, D8)` and `row_pins = (D0, D1, D2)`.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_KMK_SW1_SW2" />

KMK initialized cleanly with `KeyboardReport` active in the Shell, and I checked my PCB layout to confirm the physical diode orientation—the traces run from columns (`D6`–`D8`) through the diodes into the horizontal row traces (`D0`–`D2`), matching `DiodeOrientation.COL2ROW`.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_SWITCH_MATRIX_PCB" />

However, pressing `SW1` and `SW2` did nothing. Even after running a raw `digitalio` scanner to test both `COL2ROW` and `ROW2COL` while holding keys down, Thonny printed nothing—meaning the switch matrix connections between the switches, diodes, and XIAO pins (`D0`–`D2`, `D6`–`D8`) still need to be traced and debugged next.

<img width="1366" height="733" alt="image" src="PLACEHOLDER_DAY3_RAW_SCANNER" />

Lastly, I also journaled all the days.

**Total time spent: 3h 00m**

---
