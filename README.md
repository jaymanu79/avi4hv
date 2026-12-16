# avi4hv: any video to Amiga HAM

Convert any video into HAM6 (every Amiga) or HAM8 (AGA) videos with sound,
and play them on a real Amiga, in an emulator, or on a PC.

Based on AVI4HV / AVI4AGA and the HAMNEW / HAMAGA players by damage_x
(http://www.hyakushiki.net/), with Workbench support by Roy Schneider.
The original 2014 files are kept in [`original/`](original/).

| Path | What it is |
|---|---|
| `video2ham.py` | Converter: any video in, `.hv` (HAM6) and/or `.h8v` (HAM8) out |
| `hamview.py` | PC checker and player for `.hv` / `.h8v` files |
| `amiga/HAMPLAY` | Amiga player (HAM6 + HAM8, OCS/ECS/AGA, PAL/NTSC) |
| `amiga/hamplay.s`, `amiga/hamplay_core.s` | Player source (vasm) |
| `disk/` | Startup-Sequence, ReadMe and FS-UAE configs for a bootable test disk |
| `tests/` | Unit tests of the player core on the Musashi 68000 emulator |
| `original/` | The original BASIC converters, assembler players and shell script |

## Converter: `video2ham.py`

Requires Python 3.8+, numpy and ffmpeg/ffprobe in the PATH. Works on
Linux, macOS and Windows.

ffmpeg decodes, resizes and resamples the source directly through pipes;
no intermediate AVI or WAV file is needed.

```sh
python3 video2ham.py movie.mkv                  # HAM6, PAL timing
python3 video2ham.py -m both --ntsc movie.mkv   # HAM6 + HAM8, NTSC timing
python3 video2ham.py --start 1:00 --duration 30 -o clip movie.mp4
python3 video2ham.py --split 150 movie.mkv      # files of 150 MB at most
python3 video2ham.py --vdiv 2 --fps 25 movie.mkv # half the lines, 25 fps
python3 video2ham.py --deinterlace --vdiv 2 --fps 50 tv.mpg  # 25i -> 50 fps
python3 video2ham.py --help                     # all options
```

- **Fewer lines, more fps:** `--vdiv 2` stores one line in two and
  HAMPLAY shows each one twice (`--vdiv 4`: one in four, shown four
  times). The picture keeps its size on screen with 2 or 4 times less
  data, so 2 or 4 times more frames per second fit in the same disk speed;
  it loses vertical detail (fine for 2, blocky for 4). Raise `--fps` to
  use the gain. The repeat costs nothing to the CPU: the copper changes
  the bitplane modulo on each line.
- **Interlaced sources:** `--deinterlace` makes one picture of each field
  (ffmpeg `bwdif`), so a 25i TV recording, camcorder or DVD video gives
  50 pictures per second with real motion in each. Use it with `--fps 50`
  (`--vdiv 2` matches the vertical detail of a field). Check a source with
  `ffmpeg -i video.mpg -vf idet -frames:v 1000 -an -f null -`: mostly
  TFF/BFF means interlaced; mostly progressive (a film) gains nothing.
- **Split files:** `--split MB` cuts a long video into files of at most
  MB megabytes: `movie.hv`, `movie.001.hv`, `movie.002.hv`... Each part
  has its own header and plays on its own; HAMPLAY and `hamview.py` go on
  with the next part by themselves. Big files are slow on FFS (it walks a
  chain of index blocks to reach the data), so this helps on a CF card.
- **Aspect ratio:** the picture keeps its aspect ratio, and only the
  picture lines are stored (no black bars), so 16:9 videos are smaller and
  play faster. `--pad` restores the old full-height behaviour.
- **Sound:** normalised by default (`--no-normalize` to disable;
  `--compress` for quiet dialogue). Audio and video stay in sync over long
  videos. The video starts with its first picture: sound played before it
  (some MP4 files start the sound seconds earlier) is cut.
- **PAL / NTSC:** PAL by default: the sound period is computed for the PAL
  clock, with PAL-friendly frame rates (HAM6 16.7 fps, HAM8 12.5 fps).
  `--ntsc` uses the NTSC clock (HAM6 15 fps, HAM8 12 fps, up to 240 lines).
  HAMPLAY corrects the pitch on the other kind of machine anyway.
- **Old players:** `--legacy` writes the old `HAMV` header for HAMNEW /
  HAMAGA.

### File format `HAM2`

`"HAM2"`, then 8 big-endian 16-bit words:
1. audio samples per frame and channel
2. audio period
3. channels
4. lines (vres)
5. width (hres)
6. bitplanes (6 or 8)
7. flags (bit 0: period computed for the PAL clock)
8. reserved

Then, for each frame:
- `vres` lines, each holding its bitplanes one after another
  (`hres/8` bytes each);
- the frame's sound, as signed 8-bit samples (left channel, then right).

The old `HAMV` header has only the first 5 words, and uses the NTSC clock.

## Amiga player: `amiga/HAMPLAY`

```
HAMPLAY [BENCH] [LOOP] <file>
```

- Plays HAM6 on any Amiga and HAM8 on AGA. It detects the chipset and
  PAL/NTSC itself.
- On AGA, 320-pixel-wide videos (the default for both HAM6 and HAM8) are
  shown with the 64-bit bitplane fetch (FMODE 3): the display then uses
  about 4 times fewer chip RAM cycles, which are left for loading the
  frames. Other widths use the normal 16-bit fetch.
- Reads both `HAM2` and the old `HAMV` files.
- Runs from the Shell or from a Workbench icon.

| Control | Action |
|---|---|
| Space, or right mouse button | pause |
| Cursor Left / Right | -10 s / +10 s |
| Cursor Down / Up | -1 min / +1 min |
| Esc / Q, or left mouse button | quit |

`BENCH` reads the file as fast as possible, without sound, and reports the
frame rate this machine and disk can sustain.

`LOOP` starts the video again from the beginning when it ends, until you
quit.

Split videos (`video2ham.py --split`): play the first file, `movie.hv`.
At the end of each part HAMPLAY opens the next one (`movie.001.hv`...)
if it has the same format, and with `LOOP` goes back to `movie.hv` after
the last one. The seek keys stay within the current part.
### Measured speed

`HAMPLAY BENCH` on an A4000/040 (AmigaOS 3.2, CompactFlash card on the
internal IDE), PAL, with the default converter settings (HAM6 320 wide,
HAM8 336 wide). "16:9" and "4:3" are the shape of the source video; the
data rates are approximate.

| Video | Frame | From `RAM:` | From the CF card | Plays at |
|---|---|---|---|---|
| HAM6 16:9 (320×192) | ~47 KB | 53.8 fps (~2.5 MB/s) | 25.9 fps (~1.2 MB/s) | 16.67 fps: OK |
| HAM6 4:3 (320×256) | ~62 KB | 38.8 fps (~2.4 MB/s) | 19.6 fps (~1.2 MB/s) | 16.67 fps: OK |
| HAM8 16:9 (336×202) | ~69 KB | 30.8 fps (~2.1 MB/s) | 11.9 fps (~0.8 MB/s) | 12.5 fps: just too slow from the CF |
| HAM8 4:3 (336×256) | ~87 KB | 18.3 fps (~1.6 MB/s) | 7.1 fps (~0.6 MB/s) | 12.5 fps: too slow from the CF |

- The CF card on the A4000 IDE gives about 1.2 MB/s: the CPU copies every
  byte into chip RAM.
- HAM8 loses more than its bigger frames explain: with 8 bitplanes the
  display takes many more chip RAM cycles, which are then missing for
  the copy from the disk (visible from `RAM:` too).
- From the CF card, HAM8 needs a lower frame rate (`--fps 10`) or fewer
  lines (`--height`), or HAM6.

To rebuild the player with vasm (also runs on the Amiga:
`vasmm68k_mot_os3`):

```sh
cd amiga && vasmm68k_mot -Fhunkexe -nosym -o HAMPLAY hamplay.s
```

Or with [ASMotor](https://github.com/csoren/asmotor) (GPLv3), whose
sources are on GitHub: `tools/vasm2motor.py` copies the sources translated
to its syntax (the files in `amiga/` stay in vasm syntax), then:

```sh
git clone --recursive https://github.com/csoren/asmotor
cmake -S asmotor -B asmotor/build && cmake --build asmotor/build --target motor68k xlink
python3 tools/vasm2motor.py amiga/hamplay.s /tmp/hp
cd /tmp/hp && asmotor/build/xasm/680x0/motor68k -mc0 -mga -z00 -fg -o HAMPLAY hamplay.s
```

## PC viewer: `hamview.py`

Requires numpy; pygame for playing, ffmpeg for exporting.

```sh
python3 hamview.py --info video.hv           # check the file
python3 hamview.py video.h8v                 # play (Space, arrows, F, M, Esc...)
python3 hamview.py --export out.mp4 video.hv
python3 hamview.py --snapshot 100 f.png video.hv
```

The decoder simulates the Amiga's HAM display, so what you see is what the
Amiga shows.

## Tests

```sh
git clone https://github.com/kstenerud/Musashi
make -C tests MUSASHI=$PWD/Musashi test     # needs vasmm68k_mot in PATH (or VASM=...)
make -C tests MUSASHI=$PWD/Musashi test MOTOR=$PWD/asmotor/build/xasm/680x0/motor68k  # or ASMotor
```

## Test disk for an emulator

Make a hard disk image with `disk/`, `amiga/HAMPLAY` in its root, and a
`Videos/` folder of converted clips. For example, with amitools:

```sh
rdbtool hamtest.hdf create size=48Mi + init + add size=100% dostype=ffs bootable=1
xdftool hamtest.hdf open part=DH0 + format HAMTEST ffs + write disk/S S \
        + write amiga/HAMPLAY HAMPLAY + write Videos Videos
```

Then boot it with `disk/hamtest-a1200.fs-uae` (AGA) or
`disk/hamtest-a500.fs-uae` (ECS); you need your own Kickstart ROM. The
Startup-Sequence runs a benchmark, then plays each clip.
