# A4 firmware bring-up

This is a hardware test candidate. The MCU image has been linked for RV32IMAC and the state machines exercised on a host. The physical USB interface, startup, timing, current and sensor accuracy still require a board.

## Dependencies and build

Use the files at the root of [Sensirion embedded-i2c-scd4x](https://github.com/Sensirion/embedded-i2c-scd4x/tree/b52cebe1bb1b7050feaac75d7cd33e56c6a8a4e9) and the headers from [WCH CH32X035 EVT](https://github.com/openwch/ch32x035/tree/af1c85f9dada11d71ceaa8866b8874399567e97e). Only WCH microcontrollers are targeted. From this directory, set SCD and WCH to the two checkout roots and run the following.

```sh
sh check.sh "$SCD" "$WCH/EVT/EXAM/SRC/Peripheral/inc"
sh target/check_link.sh  # CLANG and LLD can override the tool names
# Export an allocated VID and PID first. Use station pressure in Pa or site altitude.
METERS=0 FAST=0 sh target/build.sh
```

`check.sh` links the actual Sensirion C driver with a simulated bus and exercises the same USB request handlers with RAM registers. `target/build.sh` is the GNU cross-toolchain recipe, defaulting to riscv-none-elf-gcc. Set CC for another GNU prefix. The production build refuses missing or zero IDs. The linked test used Clang LTO and LLD, with zero IDs for linking only. The GNU recipe was not run here. No test binary or borrowed USB identity is distributed. Verify linker addresses, WCH-LinkE programming and the boot sequence before attaching to a laptop. There is no USB bootloader in this firmware.

## Operation

- CH32X033F8P6 at 3.3 V with 48 MHz HSI. The [target](target/main.c) initializes stack, data and BSS, polls USBFS and uses PA10/PA11 as open-drain SCL/SDA with external switched pull-ups. PC17 serves as boot input. The DP pull-up comes on in application startup. CSRs mask CPU interrupt dispatch. The sleep path depends on PFIC wake with an enabled, pending USB request. Verify with the debugger detached.
- [CDC ACM](target/usb.h) is bus powered. Configuration 1 requests 250 mA. PA9 stays low before the control status stage completes. Suspend, reset or deconfiguration cuts LEDs, floats I²C and cuts U4, even inside a clock wait. USB is serviced during delays. SCL stretching times out after 1 ms per edge. After configuration or resume allow 1 s for discharge and 35 ms after rail enable before issuing commands.
- Portable mode checks ASC off every start without writing EEPROM. METERS accepts 0 to 3000. PRESSURE_PA accepts 70000 to 120000 and supersedes altitude. Defaults are sea level and no pressure input. Set for the bench location. FAST=0 selects 30 s mode. FAST=1 selects 5 s for comparison.
- Flashing yellow means starting or no pair of usable readings. The second reading establishes a color. Two below 800 start green. A split startup pair gives yellow. Two values ≥800 in the last three raise caution. Two consecutive ≥1500 give red. Recovery requires two below 1450 for yellow or below 750 for green. One breath spike after stable green is ignored. The 700, 700, 1600, 799, 1600 sequence therefore ends yellow. These are ventilation cues.
- A missing first or later conversion after 65 s (12 s in fast mode), CRC or bus failure, startup failure or invalid output clears the displayed reading. A double red blink accompanies recovery. Two automatic power retries are allowed. Three good conversions restore the budget. A persistent fault latches until the USB power session restarts. Results 1–399 are flagged below range without showing green. Results above 2000 through 40000 can indicate high CO₂ with the accuracy flag cleared.

## Capture

Open the Mac CDC device with DTR. The device emits CSV once per second and on fresh samples. Incoming data is discarded. Record with `python3 ../test/log.py /dev/cu.usbmodem… > run.csv` using the actual port name. The logger adds host time and marks new conversions so repeated packets cannot inflate the sample count.

| Wire column | Interpretation |
|---|---|
| uptime_ms | Awake time, wraps at 2³² ms |
| ppm, age_ms | Zero ppm means no valid conversion |
| phase | 0 off, 1 drain, 2 starting, 3 run, 4 retry, 5 latched |
| error | 0 none, 1 bus/CRC, 2 timeout, 3 invalid output, 4 setup |
| in_range | Only the 400–2000 ppm concentration interval |
| retries | Power retries since recovery |
| led_mask | Stable color, 0 none, 8 green, 16 yellow, 32 red. Blink patterns come from phase and error. |

The USB implementation covers the monitor's CDC path. It has no compliance or interoperability result. A USB-C iPhone may power the light if it configures the device. There is no verified iPhone data path.
