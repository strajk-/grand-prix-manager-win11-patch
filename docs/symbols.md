# Selected symbols (GPM.EXE v1.01, English)

From the CodeView NB09 block at the end of the exe (`python tools/cv.py GPM.EXE <regex>`). Addresses are NE
`segment:offset`; data offsets are `DGROUP:xxxx` (file offset `0xCE8A0 + xxxx`). Names are the linker's (leading
underscore = C symbol).

## Option 13 / developer
| Symbol | Address | Notes |
|---|---|---|
| `_option13` | 13:6826 | entry; called from `_handle_news` |
| `_q_opt13` | 13:68B8 | screen runner (draw/handle registration) |
| `_draw_option13` / `_handle_option13` | 13:6C90 / 13:6CBC | password compare chain at 13:6DF8..6F05 |
| `_draw_menu_options` | 13:7306 | sets `font_color = 11`; main menu, car internals/externals, driver aids |
| `_illegal_password` / `_flash_cursor` | 13:7D44 / 13:7DAA | INCORRECT PASSWORD flash |
| `_edit_team_info` | 13:7E1C | Team Data |
| `_edit_driver_dlog` / `EDIT_DRIVER` | 13:9638 / 13:96A2 | `drivers` |
| `_edit_track_dlog` / `EDIT_TRACK` | 13:9D4C / 13:9DB6 | `tracks` |
| `_create_blue_wash` | 2:C220 | `wash` |
| `_cheating_dlog`, `CHEAT_HANDLER`, `_developer_cheat` | 13:A54E, 13:A5B0, 13:A752 | dead "Development Cheat Options" dialog |
| `_game_cheat_dialog`, `_draw_cheat_dlog`, `_handle_cheat_dlog` | 2:C530, 2:C676, 2:C6D6 | dead "Game Testers' Cheat Box!" |
| `_expose_cheats` | 12:A64C | called for queued-dialog type 0x0B from `_next_queued_dialog` (12:A38C) |
| `_edit_race` / `RACE_DLOG` | 10:55C4 / 10:5720 | "Race Setup" dialog (gated by `DEVELOPMENT`) |
| `_announce_scan` | 10:1AAC | keys `a`, `j` |

## News screen
| Symbol | Address |
|---|---|
| `_add_news` | 14:7D08 |
| `_newspaper` | 14:7EA6 (defines hotspots 4 and 5) |
| `_news_keys` | 14:8040 |
| `_draw_news` | 14:8082 |
| `_handle_news` | 14:98A2 (event 5 at 14:9A27) |
| `_test_news` | 14:9DD0 |

## Palette / WinG (the Windows 11 fix)
| Symbol | Address |
|---|---|
| `_CreateIdentityPalette` | 5:CA72 (patch at 5:CAB7) |
| `_position_pcx` | 2:xxxx (calls it, then `WinGSetDIBColorTable`) |
| start-up check | 2:0000 (patch at 2:004B) |

## Globals (DGROUP)
| Symbol | Offset | Initial |
|---|---|---|
| `fIncludeStatic` | 0058 | 1 |
| `gWashColor` | 005A | 2 |
| `DEVELOPMENT` | 005C | **0** |
| `font_color` | 0064 | 10 |
| `cheat_mode` | 0065 | 0 |
| `key_pressed` | 0068 | 0 |
