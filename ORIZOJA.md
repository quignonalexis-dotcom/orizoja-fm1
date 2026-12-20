# ORIZOJA-FM1 edition

SLOOP 2.8.5 customised for the ORIZOJA-FM1 project (the genres of the ORIZOJA Discogs
collection: French Touch, Synthwave, Future Garage, Techno/EDM, Bass, Hip-hop).

## What changed from stock SLOOP 2.8.5

- **17 new factory presets**, grouped at the end of the PRESETS list under the new
  **OJA** family (`firmware/src/eng_analog.c`, `eng_digital.c`, `eng_phase.c`, bank in
  `firmware/src/ui.c`):
  - French Touch: FT BASS, DISCO CUT (ANALOG), FT KEYS (DIGITAL)
  - Synthwave: OUTRUN LD, SUNSET PAD (ANALOG), NEON BASS (DIGITAL), TURBO LD (PHASE)
  - Future Garage: GHOST PAD (DIGITAL), FG PLUCK (PHASE)
  - Techno/EDM: RAVE ACID, WAREHOUSE (ANALOG), CZ RAVE (PHASE)
  - Bass: FM WOB (DIGITAL)
  - Hip-hop: SLAP BASS, TRAP LEAD (ANALOG), CRATE KEYS (DIGITAL), CZ BELL (PHASE)
- **Level trims** for the new presets in `firmware/src/preset_trim.h` (measured with
  `tools/level_presets.py`; the stock presets' trims are untouched).
- **Boot splash**: the ORIZOJA wordmark over the four track-colour bars
  (`tools/gen_orizoja_logo.py`, wired into `tools/build.py` in place of `gen_logo.py`).
  A preview renders next to the generated header.

Everything else (engines, sequencer, effects, MIDI, storage, the editor) is stock SLOOP.

## Verified on the host (no hardware, 2026-12-20)

- Full firmware build with the JieLi toolchain + AC79 SDK: `build/felucca.fwsc`,
  610076 bytes, identity `FM-1_900`, SHA-256
  `4476fc03ecce3cef5ab47b1c0be35a2612811918e280fd6871d9a76f42fd1325`.
  Not yet flashed/tested on a real FM-1.

- `tests/ui_pages_test.c`: PASS (pages, layers, fuzz) with the new bank family.
- `tests/regress.c`: 199 golden renders, 0 changed on the stock sounds, 0 health
  failures (no clipping, no DC), the new presets inside the CPU budget
  (heaviest: WAREHOUSE, ~117 ns/sample).

## Build and flash

As stock (see BUILDING.md): on Linux/WSL (or macOS with Docker),
`./tools/get_toolchain.sh`, clone the SDK, then `./build.sh`. The package lands in
`build/felucca.fwsc` (identity `FM-1_900`, same as SLOOP); the GitHub release
attaches it as `orizoja-fm1-<version>.fwsc`. Flash it from an FM-1 installer page
in Chrome or Edge, or add this repository in SloppyLoops / the FM-1 emulator. Stock firmware v15/v16 and a
backup first; hold OCT− at power-on for the USB rescue mode.

## Regenerating

- New/changed presets: `tools/level_presets.py` re-measures levels, then
  `GOLDEN_UPDATE=1 sh tests/run_tests.sh` (review the golden.txt diff).
- Splash: `python3 tools/gen_orizoja_logo.py build/gen/sloop_logo.h`.

## OJA ROOM visualiser (v0.2.0 prototype)

HOME on the TRACKS screen opens the visualiser; SELECT to style **13/13 OJA ROOM**.
It is an original, code-drawn isometric pixel room inspired by social-room games:
no Habbo Hotel assets, sprites, names or copied artwork are included. The avatar
walks between sofa, decks, plant and centre, sits, waves, dances, and reacts to
the selected OJA genre/preset role, BPM/beat, track levels, note flashes and kick.
A speech bubble shows preset/BPM and rotating phrases; a small pet crosses the
room and disco lights react to energy/techno. Drawing stays in the existing
two-band visualiser path and reads UI-side state only: no audio/DSP changes.

Verified 2026-12-20 on host: full JieLi build, UI pages/fuzz test including
style 13, audio regression 199 golden renders with 0 changed. Not yet tested on
a real FM-1.
