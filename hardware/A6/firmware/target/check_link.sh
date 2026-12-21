#!/bin/sh
# No flashable artifact is retained. This checks target codegen, not hardware.
set -eu
: "${SCD:?Sensirion driver root}" "${WCH:?WCH root}"
t=$(cd "$(dirname "$0")" && pwd)
root=$WCH/EVT/EXAM
inc=$root/SRC/Peripheral/inc
sys=$root/USB/USBFS/DEVICE/SimulateCDC/User
core=$root/SRC/Core
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
for fast in 0 1; do
    for f in "$t/main.c" "$SCD/scd4x_i2c.c" "$SCD/sensirion_i2c.c" "$SCD/sensirion_common.c"; do
        "${CLANG:-clang}" -target riscv32-unknown-none-elf -march=rv32imac_zicsr_zifencei -mabi=ilp32 \
            -ffreestanding -Os -flto -fno-builtin -ffunction-sections -std=gnu11 -Wall -Wextra \
            -DPRESSURE_PA=99500 -DFAST="$fast" -DVID=0 -DPID=0 -DPORTSIDE_LINK_TEST -I"$t" -I"$SCD" \
            -I"$inc" -I"$core" -I"$sys" -c "$f" -o "$out/$(basename "$f").bc"
    done
    "${LLD:-lld}" -flavor gnu -m elf32lriscv --gc-sections -T "$t/image.ld" \
        -Map="$out/image.map" "$out"/*.bc -o "$out/check.elf"
    python3 - "$out/check.elf" "$fast" <<'PY'
import sys,struct
data=open(sys.argv[1],'rb').read()
assert data[:6]==b'\x7fELF\x01\x01'
h=struct.unpack_from('<HHIIIIIHHHHHH',data,16)
assert h[1]==243 and h[3]==0
flash=ram=0
for j in range(h[9]):
    kind,offset,va,pa,size,mem,flags,align=struct.unpack_from('<8I',data,h[4]+h[8]*j)
    if kind!=1:continue
    assert not size or pa+size<=60*1024
    assert va+mem<=(60*1024 if va<0x20000000 else 0x20000000+14*1024)
    flash+=size
    if va>=0x20000000:ram+=mem
assert flash and ram
print('FAST',sys.argv[2],'RV32 link, flash',flash,'static RAM',ram)
PY
done
