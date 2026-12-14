# Grand Prix Manager (MicroProse, 1995) on Windows 11 via otvdm

A 22-byte IPS patch that lets **GPM.EXE v1.01 (English)** run under [otvdm/winevdm](https://github.com/otya128/winevdm)
on a modern truecolor desktop: no colour-mode change, no compatibility flags, no launcher or shim.

No game files are included. You patch **your own copy**; the script never modifies the input file.

## Use
1. Have otvdm installed so 16-bit exes run directly.
2. Verify your exe: size 1,514,896 bytes, SHA-256
   `7CB19C22A8F5E68601300A5824D0048189680B890FDFD2C06291A85483F7D697`.
3. ```powershell
   .\patch\apply_patch.ps1 -Source E:\Games\GPM\GPM.EXE -Patch .\patch\GPM_v101_win11.ips -Output E:\Games\GPM\GPM_patched.EXE
   ```
4. Run `GPM_patched.EXE`. (The game still reads its data from the CD / install paths in `GPMMICP.INI`.)

Other languages / versions have different offsets and are **not** supported (the script refuses them).

## Tested setup
* **Disc:** original MicroProse CD, volume label `GPM_V101`, game version 1.01. The exe on the disc and the installed
  exe are byte-identical (SHA-256 above). The disc also ships French, German, Italian and Spanish exes; only the
  English one was examined.
* **Install:** done from the disc's `SETUP.EXE` **after** otvdm was already installed, using the **minimal** install
  (about 3 MB on disk; game data is read from the CD at run time). The installer reported errors under otvdm; every
  one was dismissed with **Ignore** and the installation still completed. (Not investigated further.)
* **CD path:** otvdm's `WINDOWS\GPMMICP.INI` holds `[GPM_PATHS] CD=<drive letter of the CD>` and
  `[GPM_LANGUAGE] TONGUE=ENGLISH`.
* **Host:** Windows 11 Pro 10.0.26200, otvdm build 2446 with default `otvdm.ini`, 32-bit truecolor desktop.

## What the patch changes
| File offset | Old | New | Meaning |
|---|---|---|---|
| `0x746B` | `74 03` | `90 90` | seg 2:004B - skip the "requires 256 colour mode" exit |
| `0x40917` | `74 03` | `EB 03` | seg 5:CAB7 - always take the `SYSPAL_NOSTATIC` palette path |

See [docs/analysis.md](docs/analysis.md) for the reasoning and evidence.

## Developer menu (optional)
The game still contains the developers' debug screens ("Option 13"). A flag keeps them switched off and nothing in the
shipped game ever turns it on. `patch/GPM_v101_win11_devmenu.ips` is the same fix as above with that flag set.

To open it: go to the **News** screen, click the invisible spot in the **bottom-left corner**, click the input field
and type a password:

* `wash` - type this first, it makes the text readable
* `win` - menu for driver aids, internal parts and external parts
* `debug` - team data
* `import` - graphics import tool
* `drivers` / `tracks` - driver and track editors

More detail, including what has and has not been tested, is in [docs/debug-menu.md](docs/debug-menu.md);
addresses are in [docs/symbols.md](docs/symbols.md). Back up your saves before experimenting.

## Status
Tested manually under otvdm (build 2446) on Windows 11:
* start-up, menus, Quick Start, car design screens, contracts
* test session at Silverstone, post-test report
* Save As and **loading a saved game**
* **a full race weekend**

The game only has the 2D "bird view" for sessions; there is no 3D race view to test.
**Not tested:** sound. Reports welcome.

## Rebuilding / inspecting
`tools/` has small Python helpers (NE segment parser, relocation dumper, 16-bit disassembler via `capstone`).
Run from the repo root with the original exe: `set GPM_EXE=path\to\GPM.EXE`, `pip install capstone pefile`,
then e.g. `python tools/ne.py %GPM_EXE%` or `python tools/disasm.py 5 0xca71 0xcd07`.
`patch/make_ips.py <original GPM.EXE> patch` regenerates both IPS files from the original exe.
`tools/test/gpmctl.ps1` is the (rough) screenshot/click helper used for the play-test.
