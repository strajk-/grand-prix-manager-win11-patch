# Analysis: why GPM.EXE fails under otvdm, and the fix

Binary: 16-bit NE executable, 26 segments (15 code), imports WING, WIN87EM, KERNEL, GDI, USER, KEYBOARD, COMMDLG,
MMSYSTEM. File offset of a segment = (segment-table offset << 4); code offsets below are `segment:offset`.
Seg 2 file base `0x7420`; seg 5 file base `0x33E60`.

## Symptom 1: "requires Windows to be in 256 colour mode"
`seg2:0000` (start-up) does `GetDC(0)` then `GetDeviceCaps(hdc, 0x26 /*RASTERCAPS*/) & 0x100 /*RC_PALETTE*/`; if
zero it shows the message and exits. otvdm on a truecolor desktop returns `0x7E99` (no RC_PALETTE). The check is
`cmp [bp-0x82e],0 ; je 0x50 ; jmp 0x6d` at `2:0046`. Patch `74 03` at `2:004B` to `90 90` so it always jumps on to
the normal path.
otvdm's `DIBPalette=1` ini option did not change this `GetDeviceCaps` result in testing.

## Symptom 2: crash / endless window re-creation once the check is skipped
With only patch 1 the game logged a `#GP` at `1207:C514` (`mov es:[di],dl`, ES=0) in the screen-clear loop
(`mov cx,0x280` x `0x1cc` rows) and, under `WINEDEBUG=+relay`, repeatedly re-ran window creation.
Cause: the palette routine at `seg5:CA72` builds a LOGPALETTE (256 x 4 bytes, `[bp-0x404]`):
* if `GetSystemPaletteUse(hdc) == 2 (SYSPAL_NOSTATIC)` it copies all entries from the game palette (path at `CABC`);
* otherwise (`CB9A`) it computes `n = GetDeviceCaps(hdc, NUMCOLORS) / 2` and loops `pal[i].flags = 0` for `i < n`.
  On a real 8-bit display NUMCOLORS is 20 (n = 10). Under otvdm it returned `0x800` (n = 1024), writing ~4 KB over a
  1 KB stack buffer and corrupting the frame, which produced the garbage calls seen in the trace.
Patch 2 turns the `je` at `5:CAB7` (`74 03`) into an unconditional `jmp` (`EB 03`) so the NOSTATIC path is always used.
That path uses the game's own 256 colours (black at 0, white at 255) and never queries the device.

## Evidence
* `WINEDEBUG=+relay` of the original exe: `GDI.80 GETDEVICECAPS(0020,0026) -> 7e99`, then `MESSAGEBOX`.
* After patch 1 only: `GETDEVICECAPS(0040,0018) -> 0800` followed by corruption.
* otvdm's `wing.dll16` (`WinGRecommendDIBFormat16` fills `biBitCount=8`) was ruled out as the cause.
* After both patches: intro, menus, contracts, a test session and Save As all work with correct colours.

## Caveats
* Colours were judged visually against the artwork, not compared pixel-for-pixel with a real 8-bit display.
* Forcing NOSTATIC means the 20 Windows static colours are not reserved; on truecolor WinG blits through the DIB colour
  table, so this should only matter on a genuine palette display (where this patch is not needed anyway).
* Capstone decodes 16-bit `cwd` (0x99) as `cdq` in tool output; harmless but be aware.
