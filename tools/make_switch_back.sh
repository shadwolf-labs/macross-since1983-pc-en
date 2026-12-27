# Linux, mingw-w64. Only needed if switch_back.c changes; then add the address of my_peek (4 bytes) at the end of the .bin and update SYM in switch_back.py.
G="i686-w64-mingw32"; $G-gcc -Os -ffreestanding -fno-asynchronous-unwind-tables -fno-builtin -fno-ident -fno-stack-protector -mno-stack-arg-probe -mpreferred-stack-boundary=2 -c sw.c -o sw.o 2>&1 | grep -v ld.so; $G-ld --image-base 0 -T sw.ld -e 0 -o sw.elf sw.o 2>&1 | grep -v ld.so; $G-objcopy -O binary -j .all sw.elf sw.bin; $G-objdump -h sw.elf | grep all; $G-nm sw.elf | grep my_ ; ls -l sw.bin
# sw.ld:
# SECTIONS { . = 0x4c7000; .all : { *(.entry*) *(.text*) *(.rdata*) *(.data*) *(.bss*) *(COMMON) } /DISCARD/ : { *(.eh_frame*) *(.comment*) *(.note*) *(.drectve*) *(.idata*) } }
