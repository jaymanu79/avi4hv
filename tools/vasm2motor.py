#!/usr/bin/env python3
"""vasm2motor.py SOURCE.s OUTDIR

Copy a vasm (Motorola syntax) source and the files it includes into
OUTDIR, translated for ASMotor (github.com/csoren/asmotor), so HAMPLAY
and its tests can be built without vasm. The sources themselves stay in
vasm syntax. Differences handled:

- `machine 68000`: commented out (motor68k -mc0 selects the CPU);
- `section name,type`: SECTION "name",TYPE;
- `bcc.s`: bcc.b; an unsized branch to a local label gets `.w`
  (ASMotor reads " .label" right after the mnemonic as a size);
- numeric local labels `.1`: `.n1` (ASMotor wants a letter first);
- `dcb.x n,0`: `ds.x n`, to assemble with `-z00` (fill with zeros);
- `include "path"`: the included file is translated too, next to it.
"""
import os
import re
import sys

BRANCH = r"(b(?:ra|sr|hi|ls|cc|cs|ne|eq|vc|vs|pl|mi|ge|lt|gt|le|hs|lo))"


def convert_line(line):
    if re.match(r"^\s*machine\b", line, re.I):
        return ";" + line
    m = re.match(r"^(\s*)section\s+(\w+)\s*,\s*(\w+)(.*)$", line, re.I)
    if m:
        line = f'{m.group(1)}SECTION "{m.group(2)}",{m.group(3).upper()}{m.group(4)}'
    line = re.sub(r"^(\S*\s+)" + BRANCH + r"\.s(\s)",
                  lambda m: m.group(1) + m.group(2) + ".b" + m.group(3), line, flags=re.I)
    line = re.sub(r"^(\S*\s+)" + BRANCH + r"(\s+\.)",
                  lambda m: m.group(1) + m.group(2) + ".w" + m.group(3), line, flags=re.I)
    line = re.sub(r"\bdcb\.([bwl])\s+([^,;]+),\s*0\b", r"ds.\1 \2", line, flags=re.I)
    code, sep, comment = line.partition(";")
    code = re.sub(r"(?<![\w$)'\"])\.(\d+)\b", r".n\1", code)
    return code + sep + comment


def convert_file(src, outdir, done=None):
    done = set() if done is None else done
    name = os.path.basename(src)
    if name in done:
        return
    done.add(name)
    out = []
    for line in open(src, encoding="latin-1").read().split("\n"):
        m = re.match(r'^(\s*)include\s+"([^"]+)"(.*)$', line, re.I)
        if m:
            inc = m.group(2)
            if not os.path.isabs(inc):
                inc = os.path.join(os.path.dirname(src), inc)
            convert_file(inc, outdir, done)
            out.append(f'{m.group(1)}include "{os.path.basename(inc)}"{m.group(3)}')
            continue
        out.append(convert_line(line))
    with open(os.path.join(outdir, name), "w", encoding="latin-1") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    os.makedirs(sys.argv[2], exist_ok=True)
    convert_file(sys.argv[1], sys.argv[2])
