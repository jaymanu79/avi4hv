# Unit tests of amiga/hamplay_core.s on the Musashi 68000 emulator.
#   git clone https://github.com/kstenerud/Musashi
#   make MUSASHI=path/to/Musashi test   (vasmm68k_mot in PATH, or VASM=...)
#   or with ASMotor: make MUSASHI=... MOTOR=path/to/motor68k test (xlink next to it, or XLINK=...)
MUSASHI ?= ../../Musashi
CFLAGS  ?= -O2
CFLAGS  += -I$(MUSASHI) -DM68K_ILLG_HAS_CALLBACK=M68K_OPT_ON

harness: harness.c
	$(MAKE) -C $(MUSASHI) m68kops.c
	$(CC) $(CFLAGS) -o $@ harness.c $(MUSASHI)/m68kcpu.c $(MUSASHI)/m68kops.c \
	    $(MUSASHI)/m68kdasm.c $(MUSASHI)/softfloat/softfloat.c -lm

test: harness
	MOTOR=$(MOTOR) XLINK=$(XLINK) python3 run_tests.py

clean:
	rm -f harness test.s test.bin test.lst mem.bin

.PHONY: test clean
