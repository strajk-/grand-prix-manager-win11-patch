# The hidden "Option 13" developer screens in Grand Prix Manager (v1.01)

The original source of GPM is lost, but the shipped `GPM.EXE` still contains a set of developer tools and the
CodeView symbol names for them (`_option13`, `_handle_option13`, `_edit_driver_dlog`, ...). This document describes
what they are, how to reach them, and what is verified.

**How to read this:** every statement is tagged
* **[verified]** - observed in the running game (Windows 11, otvdm build 2446, English v1.01, patched exe);
* **[code]** - read from the disassembly but *not* exercised in the game;
* **[unknown]** - open question.

Addresses are NE `segment:offset` (the segment numbers of the exe's segment table, 1-26) unless written
`DGROUP:xxxx` (offset inside the main data segment 26, file offset = `0xCE8A0 + xxxx`).

---

## 1. Quick start

1. Apply **`patch/GPM_v101_win11_devmenu.ips`** to your own copy (see the README). It is the normal Windows 11 patch
   plus one byte: the global `DEVELOPMENT` is set to 1. [verified]
2. Start the game, load or start a career, go to the main screen.
3. Click **News** (the newspaper). [verified]
4. Click the **invisible hotspot in the bottom-left corner** of the screen: a 10x10 pixel square at client
   coordinates x = 10..20, y = 440..450 (the screen is 640x480-ish; the OK button sits at x = 570, y = 409). [verified]
5. A monitor appears: **"OPTION 13 - SYSTEM SECURITY"** with a one-line input field. [verified]
6. **Click the input field once** (it loses keyboard focus whenever a dialog closes), type a password from the table
   below and press Enter. [verified]

Without `DEVELOPMENT = 1` the corner click does nothing: the handler tests the flag first. [verified in code and by
experiment: with the flag set it opens, as shipped it is dead]

## 2. The passwords

The prompt accepts these words. They are compared with the typed line by a string-compare routine over up to 50 characters
(I only tried lower case). [verified for all six]

| Type | Result | Notes |
|---|---|---|
| `wash` | Applies the "blue wash" colour remap (`_create_blue_wash`, 2:C220). | **Type this first.** Without it the text on most Option 13 screens is white on white and invisible. The effect lasts until you leave Option 13. The prompt then still says INCORRECT PASSWORD - that is expected, see below. |
| `win` | **OPTION 13 - MAIN MENU**: `1. DRIVER AIDS  2. INTERNAL PARTS  3. EXTERNAL PARTS  4. EXIT`, "Please select 1 to 4". | Press the digit, no Enter needed. `4` returns to the main game screen. |
| `debug` | **OPTION 13 - TEAM DATA**: list of all teams; click a team name for its data panel. | Read-only information screen (see 3.2). |
| `import` | **OPTION 13 - RAW/EDY IMPORT**: Filename, Width, Height, Frames, Import, Animate. | Artist tool for importing raw/`.edy` graphics. Defaults: `welcome`, 240, 120, 1, animate 10. |
| `drivers` | A normal Windows dialog **Edit Driver Parameters**. | Editable fields (see 3.3). |
| `tracks` | A normal Windows dialog **Edit Track Parameters**. | See the warning in 3.4. |

Anything else shows a flashing red/black **INCORRECT PASSWORD**. `drivers`, `tracks` and `wash` also end in that
message after they have done their work, because they do not select a new screen (this is what the code does:
the screen state stays 0, which is the "illegal password" path). [verified] Wrong passwords did **not** increase the
"Times Cheated" counter in the Team Data panel. [verified]

Exit any Option 13 screen with the **OK** (chequered flag) button at the bottom right. [verified]

## 3. The screens

### 3.1 Main menu (`win`)
`1. DRIVER AIDS`, `2. INTERNAL PARTS`, `3. EXTERNAL PARTS`, `4. EXIT`. [verified]
Screen titles for the sub-screens exist as strings: `OPTION 13 - DRIVER AIDS`, `OPTION 13 - CAR INTERNALS`,
`OPTION 13 - CAR EXTERNALS`, `OPTION 13 - TEAM DATA`, `OPTION 13 - DESIGNERS`, `OPTION 13 - ENGINEERS`, each with
"Return to main menu". [code]

**Car internals (key `2`)** lists: 1 Electrical System, 2 Cooling System, 3 Gear Box, 4 Suspension, 5 Brake System,
6 Transmission, 7 E.M.S., 8 Steering System, 9 Fuel Injection, 10 Radiator, 11 Ballast, plus a "Return to main menu"
prompt. It is keyboard driven (clicking the names does nothing). I typed `11` + Enter once: it returned to the main
menu and the car weight on the normal screen did not change (665 kg before and after). What the numbers do is
**[unknown]**; this is the most interesting screen for the weight bug and needs more investigation.
`1` (driver aids) and `3` (external parts) were **not opened**.

### 3.2 Team data (`debug`)
Lists the 16 teams of the 1995 database: Williams, Tyrrell, Benetton, McLaren, Footwork, Forti, Jordan, Redford,
Pacific, Minardi, Ligier, Ferrari, Sauber, Cassini, Tsunami, Simtek, then `Next...`. [verified]
Clicking a team shows a panel with: team name, `Times Cheated`, engines (`curr`, `#-1`, `#-2`, with the engine
name), `Team morale`, `Cash in bank`, `Loan amount`, `Borrow`, `Repay`, `Successive wins`, `Car speeds` (six
numbers) and `MU points: Race / R&D`. [verified] The panel is read-only (clicking lines does nothing).
The screen is built by `_edit_team_info` (13:7E1C). [code]

### 3.3 Edit Driver Parameters (`drivers`)
Name, Age, Races, Poles, Wins, Finishes, Fastest laps, Fame rating, and a list box of drivers. It opened on
Damon Hill with his real career numbers. [verified] Whether changes are kept after OK was **not tested**.

### 3.4 Edit Track Parameters (`tracks`)
Name, fastest lap (min/sec/ms), held by, last year's winner/team, date, qualify lap, race time, a track list and a
country list. **Warning:** in my test the two lists were empty and every field showed uninitialised garbage
(`yyyyyy...`, `31097`), so no track was loaded. Do **not** press OK in that state; Cancel is safe. [verified]
Why the lists are empty is **[unknown]** (possibly needs data the shipped game does not populate, or an otvdm issue).

### 3.5 Raw/EDY import (`import`)
Fields: Filename, Width, Height, Frames, an Import action and Animate. Not used beyond opening it. [verified]

## 4. Why `DEVELOPMENT` matters (and where it is read)

`DEVELOPMENT` is a word at `DGROUP:005C` (file offset `0xCE8FC`) that is **0 in the shipped data and never
written by any code I could find** - it was a build-time switch in the developers' builds. The patch just changes
the initial value. Seven places read it [code]:

| Where | What it gates |
|---|---|
| 14:9A27 `_handle_news` event 5 | calls `_option13` (the terminal above) - **[verified]** |
| 10:5696 `_edit_race` | creates the **RACE** dialog "Race Setup": *Default Car Data*, *Car positions from data file*, *Show car speeds*, a "Car 0 Cheat" group (*Perfect Car / Awful Car / Current Car Parameters*) and a *Track number* field |
| 10:19AF `_announce_race` | chooses between two variants of the race-announcement screen |
| 6:8754 `_draw_drivers_aids` | shows driver-aid screens of other teams, not only the player's |
| 6:D5E0 `_calc_car_speeds` | an extra debug display loop over the car-speed data |
| 2:80BB (main-menu code) | an extra condition around a main-menu action |

Setting `DEVELOPMENT = 1` also enables everything in the table that I have **not** exercised; treat a dev-flag exe
as a debug build, back up your saves, and expect surprises. (My earlier "normal" patch leaves it at 0.)

## 5. Other hidden hooks found in the code (not gated by `DEVELOPMENT`)

All **[code]** only, none tested in the game:

* **News screen key handler `_news_keys` (14:8040):** key `a` calls `_test_news` (14:9DD0); key `c` calls
  `_add_news(0,0,0)` (14:7D08). Looks like "preview a news story" helpers.
* **Race announcement screen `_announce_scan` (10:1AAC):** key `a` cycles an announcement counter 0..19 and redraws;
  key `j` sets two flag bytes to 3.
* **News hotspot 4** (client rect x=130, y=40, 10x10, event 4): draws the text *"Click Me For A Cheat!"* at
  (0, 100). I clicked it once in the dev build and saw nothing (the text may be overpainted at once). **[unknown]**
* **Main screen** (`_main_keys` 2:96FA / `_key_on_main` 2:7986): only F/H/O (and lower case) for the File / Help /
  Options menus. There is **no typed code on the main screen in GPM 1** (unlike what GPM 2 is said to have).

## 6. Dead code: the "Game Testers' Cheat Box"

The exe contains a complete cheat dialog that I could not find any caller for [code]:

* Dialog template `CHEATING`, caption **"Development Cheat Options"**: a *Player* combo box (filled with the 17 team
  slots), an *Action to take* list, buttons **DO IT!** and **Chicken Out!**.
* `_cheating_dlog` (13:A54E) shows it, `CHEAT_HANDLER` (13:A5B0) is the dialog procedure, `_developer_cheat`
  (13:A752) performs the action for the chosen player. At least two actions exist: one calls 13:3B3A, one zeroes a
  32-bit field at offset `+0xA7C` of that team's record (record size `0xBB0`).
* A second screen version: `_game_cheat_dialog` (2:C530) with `_draw_cheat_dlog` / `_handle_cheat_dlog`, titled in the
  data as *"Game Testers' Cheat Box!"*, and `_expose_cheats` (12:A64C), called for queued-dialog type `0x0B` by `_next_queued_dialog`
  (call at 12:A38C), which is the "show cheats" screen.
* Related data: `cheat_mode` (`DGROUP:0065`), the string `Times Cheated=%d` (shown in Team Data) and
  `bonus_race` / `bonus_championship` fields.

No instruction in the shipped exe loads the offsets of `_cheating_dlog` or `_game_cheat_dialog` (I checked direct
calls, near calls, function-pointer loads and the data segment) - they appear to be linked-in but unreachable.
They could still be enabled by a small patch, but how the originals were triggered is **[unknown]**.

## 7. Known limitations

* Option 13 text is white on white until you type `wash` first. Why exactly (palette index 11 is the font colour of
  `_draw_menu_options`) is not fully understood; an experiment that forced Windows' 20 static colours into the
  palette did **not** change it, so it is not part of the patches.
* Focus: after any dialog closes you must click the input field before typing.
* The behaviour of the *edit* actions (saving changes, car part numbers, ballast) is largely untested.
* Everything was tested on one machine. Other otvdm builds may differ.

## 8. How this was found (reproducible)

1. The exe ends with a **CodeView NB09** block (`tools/cv.py`) containing ~2,260 public symbol names with segment
   offsets, so functions are named `_option13`, `_handle_news`, `_news_keys`, ...
2. `tools/whereis.py` maps any `seg:off` to the nearest symbol; `tools/refs.py`, `tools/callers.py` and
   `tools/strrefs.py` find callers, address-of loads and string references (NE fixup chains followed);
   `tools/disasm.py` is a 16-bit disassembler wrapper (needs `capstone`); `tools/res.py` dumps resources.
3. Strings such as `OPTION 13 - SYSTEM SECURITY` and `Click Me For A Cheat!` led to `_handle_news` case 5, which
   tests `DEVELOPMENT` (DGROUP:005C). A search for writers of that variable found none.
4. Setting it to 1 in a test copy opened the terminal, and the six password words were read from `_handle_option13`
   (13:6DF8..6F05, strings at DGROUP:6A1E..6A5F) and then tried one by one in the game.

Example:
```
set GPM_EXE=GPM.EXE                       (the ORIGINAL exe)
python tools/cv.py %GPM_EXE% option13     (symbols matching a regex)
python tools/whereis.py %GPM_EXE% 14:9a2b
python tools/disasm.py 14 0x9a27 0x9a42
python tools/strrefs.py %GPM_EXE% 6a39    (who loads the string "debug"?)
```
