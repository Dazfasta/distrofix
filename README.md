<p align="center"><img src="data/icons/hicolor/scalable/apps/io.github.dazfasta.Distrofix.svg" width="104" alt=""></p>
<h1 align="center">Distrofix</h1>
<p align="center"><b>Fix common Linux problems with one click – no terminal needed.</b><br>It checks your computer, tells you in plain words what's wrong, and fixes it when you press a button.<br>Made for people who are new to Linux – and for everyone who'd rather not google terminal commands.</p>

<p align="center"><a href="docs/demo.mp4"><img src="docs/demo.webp" alt="Distrofix: say what is wrong, let it check everything, press a button to fix it"></a></p>

<p align="center">
<a href="https://github.com/Dazfasta/distrofix/releases/latest"><img src="docs/get-deb.png" width="230" alt="Download the .deb for Ubuntu, Mint and Debian"></a>
<a href="https://github.com/Dazfasta/distrofix/releases/latest"><img src="docs/get-rpm.png" width="230" alt="Download the .rpm for Fedora and openSUSE"></a>
<a href="#install"><img src="docs/get-arch.png" width="230" alt="Install on Arch and others"></a>
</p>

<p align="center"><a href="https://ko-fi.com/dazfasta"><img src="https://img.shields.io/badge/Donate-%E2%9D%A4-db61a2?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a></p>

## What it does

| Card | What it checks and fixes |
|---|---|
| ⭐ **Just installed Linux** | Flathub app store, video/music codecs, 32-bit support for Steam, Steam itself, the Windows dual-boot clock, SSD upkeep, swap (zram) |
| 🕘 **It worked yesterday** | Shows what was updated in the last days and lets you **go back** to the previous version – kernel, drivers, Mesa… |
| 🎮 **Game won't start** | Steam games that close right away, Wine/Proton crashes, Vulkan, 32-bit drivers, memory map limit, split-lock slowdowns, GameMode |
| 🛡️ **Anti-cheat games** | Which of your Steam games block Linux, and whether your PC is ready for Linux anti-cheat (Secure Boot, TPM, IOMMU) |
| 🔇 **No sound** | Sound system, muted or silent speakers and microphone, switch device, make a slider that is almost silent at low volume stronger – updates live while you change the volume |
| 📶 **Internet & Bluetooth** | No internet, DNS, Wi-Fi/Bluetooth switched off, hotel Wi-Fi login, printers |
| 🕹️ **Controller** | Controller not found, vibration, permissions |
| 🔧 **Drivers & firmware** | NVIDIA driver, Wi-Fi cards, missing firmware, firmware updates (fwupd), known-bad SSD firmware, **BIOS updates for ASUS boards – downloaded, put on a USB stick and installed from inside the app** |
| 🌙 **Sleep & wake** | NVIDIA sleep problems, what woke the computer |
| 🔒 **Safety & updates** | Updates waiting, firewall, system snapshots, remote login |
| 🐢 **Computer is slow** | Full disks, package cache, logs, crash dumps, temperature, memory, programs hogging the processor |
| 🪟 **Coming from Windows** | Opening the Windows drive, Linux programs that replace Photoshop, Office, Premiere and more |

Press **Check everything** to see every problem at once:

![Check everything](screenshots/check.png)

| | |
|---|---|
| ![Just installed Linux](screenshots/setup.png) | ![Game won't start](screenshots/games.png) |

## Works on every big distro

Arch, Manjaro, EndeavourOS · Ubuntu, Linux Mint, Pop!_OS, Debian · Fedora · openSUSE ·
Bazzite, SteamOS and other image-based systems.
Distrofix finds the right package tool by itself.

## Safe by design

- **Nothing changes until you press a button.** Checking only reads.
- Before a fix runs you see exactly what it will do, including the command.
- Admin rights are asked for through your desktop's normal password prompt, only for that one fix.
- Every fix shows a progress bar and the full log.

## Install

**Download, double-click, install** – from the [latest release](https://github.com/Dazfasta/distrofix/releases/latest):

| Your Linux | Download |
|---|---|
| Ubuntu 24.04+, Linux Mint 22+, Pop!_OS, Zorin, Debian 13 | `distrofix_<version>_all.deb` |
| Fedora, openSUSE | `distrofix-<version>-1.noarch.rpm` |

Double-click the file and press **Install** in your app store. Distrofix then shows up in your app menu,
and updates itself from inside the app (it asks for your password once per update).

<details><summary>Arch, Manjaro, EndeavourOS, Bazzite, SteamOS – or install from source</summary>

You need Python 3 with GTK 4 and libadwaita – the installer adds them if they're missing.

```sh
git clone https://github.com/Dazfasta/distrofix
cd distrofix
./install.sh
```

Distrofix installs for your user only. Remove it again with `./install.sh uninstall`. An AUR package is on the way.
</details>

## Languages

English, German, Spanish, French, Polish, Portuguese, Russian and Swedish. The app follows your system language; change it under ☰ → Settings.
Missing your language? Copy `src/locale_sv.py` to `locale_<code>.py`, translate the right-hand side and open a pull request.

## Settings

Dark/light mode, language, and an optional **daily check** that sends you a notification if something is wrong.

**Updates:** when a new Distrofix is out, a bar at the top of the window says so – press **Update** (no password needed).
You can also press **Check for updates** at the bottom of Settings.

## Contributing

Each card is a small Python file in `src/recipes/`. A check returns a result, and optionally a fix (a command).
Try a card from the terminal with `python3 src/app.py --check sound` (`--list` shows all cards).

## Support

Distrofix is free. If it saved you some time, a small gift on Ko-fi keeps it going – or give it a ⭐ so that others find it.

<a href="https://ko-fi.com/dazfasta"><img src="https://img.shields.io/badge/Donate-%E2%9D%A4-db61a2?style=for-the-badge&logo=kofi&logoColor=white" alt="Donate on Ko-fi"></a>

## License

GPL-3.0
