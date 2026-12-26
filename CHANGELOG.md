# Changelog

## 0.2.3

- **Almost silent at low volume?** Linux turns the sound down more than Windows does, so 20% can seem like nothing at all.
  The No sound card now has a button that makes the low part of the volume slider stronger. 100% stays as loud as it was,
  nothing is amplified, and no extra program is installed. **Put back** undoes it at any time. Works for speakers,
  headsets and laptops with a volume of their own (not HDMI), and needs WirePlumber 0.5 or newer – on Ubuntu 24.04 the button is not shown

## 0.2.2

- **Controller:** speakers, mice and keyboards from Logitech, Razer, Sony or Microsoft are no longer taken for a controller without a driver.
  Distrofix now looks at what the device says it is, not only at who made it. And not having a controller is no longer
  a problem in Check everything

## 0.2.1

- **Dark mode is one simple choice:** follow the device, on or off
- Clearer Swedish texts

## 0.2.0

- **Feedback inside the app:** write what is good, wrong or missing and press Send. No account needed (Settings → Send feedback)
- **Report a problem** works the same way now: no more GitHub page. Your system info and what Distrofix found are shown in the
  window before anything is sent, with your user name removed.
- **Donate:** Distrofix is free. If you want to give something back, there is a Donate row in Settings.

## 0.1.9

- **Undo** – after a fix, the "Fixed" message has an **Undo** button for 15 seconds whenever the change
  can be reversed: volume, mute, sound device, sound card mode, services, Wi-Fi and Bluetooth, the clock
  setting, apps from Flathub, newly installed packages, zswap and PulseAudio. Restarts, firmware and
  repairs can't be undone, so they show no button.
- **Lighter:** the window uses about a quarter of the memory (≈ 340 → 90 MB)

## 0.1.8

- **No sound: the tricky cases** (thanks for asking, u/dariargos):
  - Bluetooth headset stuck in muffled "headset mode" – one click back to high quality
  - HDMI, USB headset or dock that is switched off – one click turns it on
  - Old PulseAudio running next to PipeWire – turns it off for good
  - Newer laptops with no sound card at all – installs the missing sound firmware (SOF)
- `.rpm` on openSUSE now pulls in everything the app needs
- Demo GIF in the README

## 0.1.7

- **zswap** (thanks for the idea, u/tuvaniko): if your swap is on the disk, Distrofix offers to turn on zswap, which compresses memory before it goes to the disk – faster, and easier on the SSD. If zswap and zram are both on, it offers to turn zswap off so memory isn't compressed twice. Works at every start, no bootloader changes.

## 0.1.6

- **Download and double-click to install** – `.deb` for Ubuntu, Linux Mint, Pop!_OS and Debian 13, `.rpm` for Fedora and openSUSE. No terminal needed.
- Installed from a package? Distrofix still updates itself from inside the app – it asks for your password once per update.
- Arch and image-based distros: use `./install.sh` for now – an AUR package is on the way.

## 0.1.5

- **Report a problem** – under every card and on Check everything. Opens GitHub with your system info and what Distrofix found already filled in. Your user name and home folder are hidden, and nothing is sent until you post it yourself.
- No sound: virtual sound devices now show their real name instead of "(null)"

## 0.1.4

- **Coming from Windows** now suggests both **LibreOffice** (free and open, comes with most distros) and **ONLYOFFICE** (looks like Microsoft Office, best with Word and PowerPoint files) – each with its own install button and a short note
- A suggestion disappears when you already have that program

## 0.1.3

- **Updates from inside the app** – when a new version is out, a bar at the top of the window says so. Press **Update**: it downloads and installs with a progress bar and restarts – no password needed. **Check for updates** is at the bottom of Settings.
- **Coming from Windows** now suggests **LibreOffice** instead of ONLYOFFICE, and no longer suggests programs you already have (from Flatpak or your distro)

## 0.1.2

Distrofix now speaks 8 languages: English, Deutsch, Español, Français, Polski, Português, Русский and Svenska. It follows your system language, or pick one under ☰ → Settings → Language.

## 0.1.1

- Live sound page is much lighter: it only re-checks when something actually changes
- Works on Ubuntu 24.04 (older libadwaita)
- Remembers the window size

## 0.1.0

First release.

- 12 cards: Just installed Linux, It worked yesterday, Game won't start, Anti-cheat, No sound, Internet & Bluetooth, Controller, Drivers & firmware, Sleep, Safety & updates, Computer is slow, Coming from Windows
- One-click fixes with progress bars; nothing changes until you press a button
- Works on Arch, Ubuntu/Debian, Fedora, openSUSE and image-based systems (Bazzite, SteamOS, Silverblue)
- In-app BIOS updates for ASUS boards
- English and Swedish
