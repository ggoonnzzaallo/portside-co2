# A6 firmware bring-up

This is a hardware test candidate. The MCU image has been linked for RV32IMAC and the state machines exercised on a host. The physical USB interface, startup, timing, current and sensor accuracy still require a board.

## Dependencies and build

Use the files at the root of [Sensirion embedded-i2c-scd4x](https://github.com/Sensirion/embedded-i2c-scd4x/tree/b52cebe1bb1b7050feaac75d7cd33e56c6a8a4e9) and the headers from [WCH CH32X035 EVT](https://github.com/openwch/ch32x035/tree/af1c85f9dada11d71ceaa8866b8874399567e97e). Only WCH microcontrollers are targeted. From this directory, set SCD and WCH to the two checkout roots and run the following.

```sh
sh check.sh "$SCD" "$WCH/EVT/EXAM/SRC/Peripheral/inc"
sh target/check_link.sh  # CLANG and LLD can override the tool names
# Export an allocated VID and PID first. Use station pressure in Pa or site altitude.
METERS=0 FAST=0 sh target/build.sh
```

`check.sh` links the actual Sensirion C driver with a simulated bus and exercises the same USB request handlers with RAM registers. `target/build.sh` is the GNU cross-toolchain recipe, defaulting to riscv-none-elf-gcc. Set CC for another GNU prefix. The production build refuses missing or zero IDs. The linked test used Clang LTO and LLD, with zero IDs for linking only. The GNU recipe enables zicsr and zifencei. The GNU toolchain was unavailable. The Clang test links used 99,500 Pa to exercise the pressure command. No test binary or borrowed USB identity is distributed. Verify linker addresses, WCH-LinkE programming and the boot sequence before attaching to a laptop. There is no USB bootloader in this firmware.

## Operation

- CH32X033F8P6 at 3.3 V with 48 MHz HSI. The [target](target/main.c) initializes stack, data and BSS, polls USBFS and emulates open-drain SCL/SDA on PA10/PA11 using external switched pull-ups. The [driver](target/bus.h) preloads low, alternates low output and floating input, and floats both lines before PA9 goes low. No active high on either bus pin. See [WCH §8.3.1.2](https://ch32-riscv-ug.github.io/CH32X035/datasheet_en/CH32X035RM.PDF#page=67). PC17 serves as boot input. The DP pull-up comes on in application startup. CSRs mask CPU interrupt dispatch. The sleep path depends on PFIC wake with an enabled, pending USB request. Verify with the debugger detached.
- [CDC ACM](target/usb.h) is bus powered. Configuration 1 requests 250 mA. PA9 stays low before the control status stage completes. Suspend, reset or deconfiguration cuts LEDs, floats I²C and cuts U4, even inside a clock wait. USB is serviced during delays. SCL stretching times out after 1 ms per edge. After configuration or resume allow 1 s for discharge and 60 ms after rail enable before issuing commands.
- Portable mode checks ASC off every start without writing EEPROM. METERS accepts 0 to 3000. PRESSURE_PA accepts 70000 to 120000 and supersedes altitude. Defaults are sea level and no pressure input. Set for the bench location. FAST=0 selects 30 s mode. FAST=1 selects 5 s for comparison.
- Flashing yellow means starting or no pair of usable readings. The second reading establishes a color. Two below 800 start green. A split startup pair gives yellow. Two values ≥800 in the last three raise caution. Two consecutive ≥1500 give red. Recovery requires two below 1450 for yellow or below 750 for green. One breath spike after stable green is ignored. The 700, 700, 1600, 799, 1600 sequence therefore ends yellow. These are ventilation cues.
- A missing first or later conversion after 65 s (12 s in fast mode), CRC or bus failure, startup failure or invalid output clears the displayed reading. A double red blink accompanies recovery. Two automatic power retries are allowed. Three good conversions restore the budget. A persistent fault latches until an MCU reset or power cycle. The retry budget and latch survive suspend, resume and USB reset. Results 1–399 are flagged below range without showing green. Results above 2000 through 40000 can indicate high CO₂ with the accuracy flag cleared.

## Regression checks

The real worker commits state only when a bus transaction is not cancelled. Host tests inject 48 interruptions during setup and readiness polling, covering suspend, reset and deconfiguration with a clean or partially used retry budget. The pin-level harness checks held SCL, ACK/NACK, floating release and cancellation during 229 USB service opportunities. The controller maintains endpoint halt status, resets toggles on clear, rejects unavailable endpoints and reports CDC serial state on EP1. The EP3 buffer carries only the latest report. The device formats in a separate buffer, sets NAK, and checks engine idle and pending flags together before writing EP3. If busy it retries after servicing USB. A simulated 725 ppm reading, then 1700 ppm and a timeout at t=125 s now results in a zero-ppm fault report. Data already inside host buffers still need the timestamp checks below. Validate on a real host.

## Capture

Open the Mac CDC device with DTR. The device emits CSV once per second and on fresh samples. The host can request an immediate echo for timing. Other input has no effect on measurements. Record with `python3 ../test/log.py /dev/cu.usbmodem… > run.csv` using the actual port name. The logger adds host time and marks new conversions so repeated packets cannot inflate the sample count.

| Wire column | Interpretation |
|---|---|
| uptime_ms | Awake time, wraps at 2³² ms |
| ppm, age_ms | Zero ppm means no valid conversion |
| phase | 0 off, 1 drain, 2 starting, 3 run, 4 retry, 5 latched |
| error | 0 none, 1 bus/CRC, 2 timeout, 3 invalid output, 4 setup |
| in_range | Only the 400–2000 ppm concentration interval |
| retries | Power retries since recovery |
| led_mask | Stable color, 0 none, 8 green, 16 yellow, 32 red. Blink patterns come from phase and error. |
| sequence | Conversion counter, increments on valid bus samples, preserved across USB pauses |
| mode_s | Requested sample period, 5 or 30 |

| echo | Decimal 32-bit value from the latest timing request, or zero before synchronization |

A6 changes the protocol. Use the matching [logger](../test/log.py). It writes a challenge consisting of an exclamation mark, eight lowercase hex digits and LF. EP2 accepts split requests. A new nonzero value forces an EP3 report. The logger requires the echo within 350 ms and two consistent device intervals. A gap, mismatched echo, malformed input or wall clock discontinuity requires a new challenge. A read-only stdin feed cannot establish freshness. The sequence and heartbeat are still available on the wire without a challenge.

A rolling median estimates host time per device tick from monotonic timestamps and projects the reading back by its age. Epoch timestamps are estimates. Retain only new_reading=1 and timing=ok for pairing. The replay suite exercises eight rates with and without jitter and a 120-second paced backlog. It does not characterize physical latency. Verify end-to-end timing against a reference clock before relying on accuracy.

Mac interoperability, iPhone configuration, LED power, data access, sleep and compliance are open. A successful mock transfer does not establish actual PHY timing or DMA behavior.
