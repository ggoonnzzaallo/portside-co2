#!/bin/sh
set -eu
dir=$(cd "$(dirname "$0")" && pwd)
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cc -std=c11 -Wall -Wextra -Werror "$dir/indicator_test.c" -o "$out/ind"
"$out/ind"
cc -std=c11 -Wall -Wextra -I"$1" "$dir/portside_test.c" "$1/scd4x_i2c.c" "$1/sensirion_i2c.c" "$1/sensirion_common.c" -o "$out/scd"
"$out/scd"
if [ "$#" -ge 2 ]; then
  cc -std=c11 -Wall -Wextra -Werror -I"$1" -I"$2" "$dir/target/usb_test.c" -o "$out/usb"
  "$out/usb"
  cc -std=c11 -Wall -Wextra -Werror -I"$1" -I"$2" "$dir/target/cancel_test.c" "$1/scd4x_i2c.c" "$1/sensirion_i2c.c" "$1/sensirion_common.c" -o "$out/cancel"
  "$out/cancel"
fi
cc -std=c11 -Wall -Wextra -Werror "$dir/target/bus_test.c" -o "$out/bus"
"$out/bus"
