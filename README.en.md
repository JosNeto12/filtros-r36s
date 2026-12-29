# Filtros R36S

[![version](https://img.shields.io/badge/version-0.13.0_beta-5b6cff)](CHANGELOG.md) [![license](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

[Español](README.md) · **English**

Choose how each system looks on your R36S, with a live preview and no RetroArch menus. It also adds an on-screen volume and brightness bar, and a menu for the power button.

![Main menu](docs/centro.png) ![Super Nintendo filters](docs/filtros.png)

> **Beta.** Fully working on an R36S clone with ArkOS (R36S-V12 board), and tested on PC with RetroArch 1.18 and 1.22. Other models still need testing: back up your SD card first and [tell us how it went](../../issues/new/choose).

## Features
- **Main menu:** your systems in a grid, each with its icon and current filter. Open one to change its filter.
- **Settings:** language, which systems to show, and remove all filters at once.
- **15 systems:** Game Boy, Game Boy Color, Game Boy Advance, NES, Super Nintendo, Mega Drive, Neo Geo, Arcade, Master System, Game Gear, PlayStation, PC Engine, Neo Geo Pocket Color, WonderSwan Color and Atari Lynx. Shows systems with games, or all of them (Settings).
- **Built-in filters:** 12 Game Boy palettes, plus screen colors, LCD grid, scanlines and CRT for the other systems.
- **RetroArch filters:** finds your `.glslp` presets and loose `.glsl` files, homemade ones included, and flags new ones. 529 of the 625 in the [official collection](https://github.com/libretro/glsl-shaders) work; the rest need features this chip lacks.
- **Your current filter:** shows what each system already uses and leaves it alone until you save another.
- **Speed:** measures each filter in milliseconds and warns you if it may be slow.
- **Languages:** Spanish, English, Portuguese, French, Chinese and Japanese. French, Chinese and Japanese still need review by a speaker; corrections are welcome.
- **Colors:** taken from your EmulationStation theme, light or dark.
- **Optional extras:** a volume and brightness bar over any game, and a Sleep / Power off / Cancel menu when you hold the power button for 2 seconds. A short press still sleeps.

![The systems with different filters](docs/consolas.png)

![Filter list](docs/lista.png) ![Volume bar](docs/barra.png)

<sub>The volume bar picture is a mockup made with the real graphics.</sub>

### Connect to PC
Turns the console into a USB drive, so you can copy games without removing the SD card.

![Connect to PC](docs/conectar.png)

1. Open **Ports > Conectar a la PC** and plug a USB **data** cable into the **OTG** port.
2. Copy your files. The PC only sees the games partition, and you cannot play meanwhile.
3. When done, **eject the drive on the PC**. The console goes back to the menu by itself.

Works on an R36S clone with ArkOS and kernel 5.10. On other models the port may not carry data. It needs the `ports/filtros` folder. If something fails, the log is in `tools/R36S/usb_log.txt`.

## Requirements
- R36S or clone running **ArkOS** or a derivative, with a 640×480 screen.
- RetroArch with `video_driver = "gl"` (the ArkOS default).
- For the extras: **kernel 5.6 or newer** (check with `uname -r`). On older kernels, volume shows as a text message and the power menu does not open.

## Install
1. Download the zip from [Releases](../../releases).
2. Copy `ports` and `tools` to the games partition of your SD card and merge the folders.
3. On the console, open **Ports > Filtros**. Press START for Settings and change the language there.
4. For the extras, open **Ports > Instalar barra de volumen** once and reboot. It installs the power menu too.

## Controls

Main menu: **A** opens a system, **START** opens Settings, **B** exits. Inside a system:

| Button | Action |
|---|---|
| L1 / R1 | Change system |
| D-pad | Move and change values |
| A | Open the filter list |
| X | Hide the panel |
| Y | Change the preview scene |
| START | Save |
| SELECT | Remove the filter from this system |
| B | Back to the menu |

Filters apply the next time you open a game. To add more, copy `.glslp` files with their folders into `ports/filtros/extra`.

## Missing systems
- **Can be added:** Atari 2600, 5200 and 7800, MSX, ColecoVision, SG-1000, Super Game Boy and Virtual Boy.
- **Unlikely:** Nintendo 64, Dreamcast, Saturn and PSP already push the chip hard. Nintendo DS does not run on RetroArch, so these filters do not apply.

## Uninstall
- **Filters:** press SELECT on each system; your previous settings are restored. Then delete `ports/Filtros.sh` and `ports/filtros`.
- **Extras:** open **Options > Tools > R36S > Quitar mejoras** and reboot.

## Problems
**[Report a bug or send a suggestion](../../issues/new/choose)** (GitHub account needed). These files help a lot, if they exist: `error.txt` and `salida.txt` in `ports/filtros`, `barra_log.txt` and `mejoras_log.txt` in `tools/R36S`. Check them before posting.

## License
Code and artwork: [MIT](LICENSE). Outfit and Noto Sans CJK fonts: [SIL OFL 1.1](ports/filtros/OFL.txt). No games, BIOS files or third-party filters are included. System names belong to their owners; this project is not affiliated with them.

Made by [JosNeto12](https://github.com/JosNeto12) with help from Claude.
