#!/bin/sh
# SCD=/path/to/sensirion WCH=/path/to/ch32x035 VID=... PID=... sh target/build.sh
set -eu
: "${SCD:?set SCD to the Sensirion driver root}" "${WCH:?set WCH to the WCH repo root}"
: "${VID:?supply allocated USB VID}" "${PID:?supply allocated PID under that VID}"
t=$(cd "$(dirname "$0")" && pwd)
base=$WCH/EVT/EXAM
compiler=${CC:-riscv-none-elf-gcc}
"$compiler" -march=rv32imac_zicsr_zifencei -mabi=ilp32 -Os -ffreestanding -fno-builtin \
  -std=gnu11 -ffunction-sections -fdata-sections -nostdlib -msmall-data-limit=0 \
  -Wl,--gc-sections,--no-relax -T "$t/image.ld" -I"$t" -I"$SCD" \
  -I"$base/SRC/Core" -I"$base/SRC/Peripheral/inc" \
  -I"$base/USB/USBFS/DEVICE/SimulateCDC/User" \
  -DVID="$VID" -DPID="$PID" -DFAST="${FAST:-0}" -DMETERS="${METERS:-0}" \
  -DPRESSURE_PA="${PRESSURE_PA:-0}" "$t/main.c" "$SCD/scd4x_i2c.c" \
  "$SCD/sensirion_i2c.c" "$SCD/sensirion_common.c" -lgcc -o portside.elf
