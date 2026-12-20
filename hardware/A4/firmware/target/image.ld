ENTRY(_start)
MEMORY {
  FLASH (rx) : ORIGIN = 0, LENGTH = 60K
  RAM (rwx) : ORIGIN = 0x20000000, LENGTH = 16K
}
SECTIONS {
  .text : { KEEP(*(.init)) *(.text*) *(.rodata* .srodata*) . = ALIGN(4); } > FLASH
  .data : { _data = .; *(.data* .sdata*) . = ALIGN(4); _edata = .; } > RAM AT> FLASH
  _load = LOADADDR(.data);
  .bss (NOLOAD) : { _bss = .; *(.bss* .sbss* COMMON) . = ALIGN(4); _end = .; } > RAM
  _stack = ORIGIN(RAM) + LENGTH(RAM);
  ASSERT(_stack - _end >= 2048, "RAM exceeds stack reservation")
}
