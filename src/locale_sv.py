"""Svenska."""
T = {
    # app
    "What's wrong?": "Vad krånglar?",
    "Pick a problem. The app checks your computer and shows what to do – no terminal needed.":
        "Välj ett problem. Appen kollar datorn och visar vad som ska göras – ingen terminal behövs.",
    "Describe it, e.g. \"no sound in Discord\"…": "Beskriv det, t.ex. \"inget ljud i Discord\"…",
    "Check again": "Kolla igen", "Checking your computer…": "Kollar datorn…",
    "Found {} problem(s)": "Hittade {} problem", "Everything looks fine": "Allt ser bra ut",
    "Press a button to fix it. Nothing changes until you do.":
        "Tryck på en knapp för att fixa. Inget ändras förrän du gör det.",
    "Command:": "Kommando:", "This needs your password.": "Det här kräver ditt lösenord.",
    "Cancel": "Avbryt", "That didn't work": "Det gick inte", "Unknown error": "Okänt fel", "OK": "OK",
    "Could not run a check": "En kontroll gick inte att köra",
    "pkexec is missing, so admin fixes can't run.": "pkexec saknas, så admin-fixar kan inte köras.",
    # sound
    "No sound": "Inget ljud", "Speakers, headset, microphone": "Högtalare, headset, mikrofon",
    "Restart sound": "Starta om ljudet",
    "Restarts the sound system. Sound cuts out for a second.":
        "Startar om ljudsystemet. Ljudet försvinner en sekund.",
    "PipeWire tools are not installed": "PipeWire-verktygen är inte installerade",
    "Your system has no 'wpctl', so it probably doesn't use PipeWire. Most modern distros use PipeWire for sound.":
        "Systemet saknar 'wpctl', så det använder troligen inte PipeWire. De flesta moderna distar använder PipeWire.",
    "The sound system is not running": "Ljudsystemet körs inte", "Not running: {}": "Körs inte: {}",
    "The sound system is running": "Ljudsystemet körs",
    "No speakers or headphones found": "Inga högtalare eller hörlurar hittades",
    "The computer can't see any sound output. Check the cable or USB, then restart sound.":
        "Datorn ser ingen ljudutgång. Kolla sladden eller USB:n och starta om ljudet.",
    "Sound plays through: {}": "Ljudet spelas genom: {}",
    "If this is the wrong device, pick another one in Settings → Sound.":
        "Är det fel enhet? Välj en annan i Inställningar → Ljud.",
    "Your speakers are muted": "Högtalarna är avstängda (mute)", "Unmute": "Slå på ljudet",
    "The volume is almost zero ({}%)": "Volymen är nästan noll ({} %)", "Set to 50%": "Sätt till 50 %",
    "Volume is {}%": "Volymen är {} %",
    "No microphone found": "Ingen mikrofon hittades",
    "Plug in a headset or microphone if you want to talk in games or calls.":
        "Koppla in ett headset eller en mikrofon om du vill prata i spel eller samtal.",
    "Your microphone is muted ({})": "Mikrofonen är avstängd ({})",
    "The microphone volume is almost zero": "Mikrofonvolymen är nästan noll", "Set to 80%": "Sätt till 80 %",
    "Microphone works: {} ({}%)": "Mikrofonen fungerar: {} ({} %)",
    # controller
    "Controller": "Handkontroll", "Not found / no vibration": "Hittas inte / ingen vibration",
    "Controller found: {}": "Handkontroll hittad: {}",
    "A controller is plugged in, but its driver isn't loaded": "En kontroll är inkopplad men drivrutinen är inte laddad",
    "Load driver": "Ladda drivrutin",
    "Loads the Xbox-style controller driver (xpad).": "Laddar drivrutinen för Xbox-kontroller (xpad).",
    "A controller is plugged in, but it doesn't show up as a gamepad":
        "En kontroll är inkopplad men syns inte som handkontroll",
    "Many controllers have modes. Try the Xbox mode (often: hold a button combo while plugging in, see the manual).":
        "Många kontroller har lägen. Prova Xbox-läget (ofta en knappkombination när du kopplar in, se manualen).",
    "No controller found": "Ingen handkontroll hittades",
    "Plug it in with a cable first. If it's wireless, check that the dongle is in and the controller is on.":
        "Koppla in den med sladd först. Är den trådlös – kolla att donglen sitter i och att kontrollen är på.",
    "Vibration is supported: {}": "Vibration stöds: {}", "No vibration on {}": "Ingen vibration på {}",
    "The driver doesn't support vibration for this model. Switching the controller to Xbox mode often helps.":
        "Drivrutinen stöder inte vibration för den här modellen. Att byta kontrollen till Xbox-läge brukar hjälpa.",
    "Games may not be allowed to read the controller": "Spel kanske inte får läsa kontrollen",
    "Games can read the controller": "Spel kan läsa kontrollen",
    # slow
    "Computer is slow": "Datorn är seg", "Full disk, hot processor, low memory": "Full disk, varm processor, lite minne",
    "System disk": "Systemdisken", "Home folder": "Hemmappen",
    "{}: {} free of {} ({:.0f}% used)": "{}: {} ledigt av {} ({:.0f} % använt)",
    "Show what's using space": "Visa vad som tar plats",
    "A nearly full disk makes everything slow and can stop updates and games.":
        "En nästan full disk gör allt segt och kan stoppa uppdateringar och spel.",
    "Package cache is small ({})": "Paketcachen är liten ({})",
    "Old update files use {}": "Gamla uppdateringsfiler tar {}",
    "Copies of every downloaded update are kept. They're safe to remove.":
        "Kopior av alla nedladdade uppdateringar sparas. De är säkra att ta bort.",
    "Clean up": "Städa", "Removes old downloaded update files. Installed programs are not touched.":
        "Tar bort gamla nedladdade uppdateringsfiler. Installerade program rörs inte.",
    "System logs are small ({})": "Systemloggarna är små ({})", "System logs use {}": "Systemloggarna tar {}",
    "Shrink to 200 MB": "Krymp till 200 MB", "Deletes the oldest system log entries.": "Tar bort de äldsta loggraderna.",
    "The processor is very hot ({:.0f} °C)": "Processorn är väldigt varm ({:.0f} °C)",
    "It slows itself down to cool off. Clean dust from the fans and check that nothing is running in the background.":
        "Den saktar ner sig själv för att svalna. Rensa damm från fläktarna och kolla att inget körs i bakgrunden.",
    "The processor is warm ({:.0f} °C)": "Processorn är varm ({:.0f} °C)",
    "Processor temperature is fine ({:.0f} °C)": "Processorns temperatur är bra ({:.0f} °C)",
    "Memory: {} free of {}": "Minne: {} ledigt av {}",
    "Almost all memory is used, so the computer swaps to disk. Close programs you don't need (browser tabs use a lot).":
        "Nästan allt minne används, så datorn använder disken istället. Stäng program du inte behöver (webbflikar tar mycket).",
    "No program is hogging the processor": "Inget program belastar processorn",
    "{} is using a lot of processor power ({:.0f}%)": "{} använder mycket processorkraft ({:.0f} %)",
    "If you don't need it right now, close it.": "Stäng det om du inte behöver det just nu.",
    "Crash reports use {}": "Kraschrapporter tar {}",
    "When programs crash, a copy of their memory is saved here.":
        "När program kraschar sparas en kopia av deras minne här.",
    "Delete crash reports": "Ta bort kraschrapporter",
    "Deletes saved crash reports. Nothing else is touched.": "Tar bort sparade kraschrapporter. Inget annat rörs.",
}
T.update({
    "Xbox controllers over Bluetooth need the 'xpadneo' driver for vibration: https://github.com/atar-axis/xpadneo":
        "Xbox-kontroller via Bluetooth behöver drivrutinen 'xpadneo' för vibration: https://github.com/atar-axis/xpadneo",
    "/dev/input/{} isn't readable for your user. Usually Steam's udev rules fix this (package 'steam-devices' or 'game-devices-udev').":
        "/dev/input/{} går inte att läsa för din användare. Oftast löser Steams udev-regler det (paketet 'steam-devices' eller 'game-devices-udev').",
    # drivers
    "Drivers & firmware": "Drivrutiner & firmware", "Missing drivers, firmware updates": "Saknade drivrutiner, firmware-uppdateringar",
    "Installed from your distro's official repositories.": "Installeras från din distros officiella förråd.",
    "NVIDIA driver is installed ({})": "NVIDIA-drivrutinen är installerad ({})",
    "Without NVIDIA's driver, games run very slowly and DLSS/ray tracing don't work.":
        "Utan NVIDIAs drivrutin går spel väldigt segt och DLSS/ray tracing fungerar inte.",
    "Install NVIDIA driver": "Installera NVIDIA-drivrutin",
    "For GeForce GTX 16xx / RTX 20 and newer. Restart the computer afterwards.":
        "För GeForce GTX 16xx / RTX 20 och nyare. Starta om datorn efteråt.",
    "Ubuntu picks the right driver for your card. Restart afterwards.": "Ubuntu väljer rätt drivrutin för kortet. Starta om efteråt.",
    "{} is using the basic driver ({})": "{} använder grunddrivrutinen ({})", "none": "ingen",
    "On Fedora, turn on RPM Fusion in Software → Software Repositories, then install 'akmod-nvidia'.":
        "På Fedora: slå på RPM Fusion i Programvara → Programvaruförråd och installera 'akmod-nvidia'.",
    "No driver for: {}": "Ingen drivrutin för: {}", "Install Wi-Fi driver": "Installera Wi-Fi-drivrutin",
    "Broadcom Wi-Fi needs an extra driver. Restart afterwards.": "Broadcom-Wi-Fi behöver en extra drivrutin. Starta om efteråt.",
    "Broadcom Wi-Fi cards need an extra driver.": "Broadcom-Wi-Fi-kort behöver en extra drivrutin.",
    "The card has no driver. Often the firmware is missing – see below.": "Kortet har ingen drivrutin. Ofta saknas firmware – se nedan.",
    "Network cards have drivers": "Nätverkskorten har drivrutiner",
    "No missing firmware files": "Inga firmware-filer saknas",
    "{} firmware file(s) are missing": "{} firmware-fil(er) saknas",
    "Some hardware (often Wi-Fi, Bluetooth or graphics) can't start without them.":
        "Viss hårdvara (ofta Wi-Fi, Bluetooth eller grafik) kan inte starta utan dem.",
    "Install firmware": "Installera firmware", "Installs the firmware package. Restart afterwards.": "Installerar firmware-paketet. Starta om efteråt.",
    "Firmware updates can't be checked": "Firmware-uppdateringar kan inte kollas",
    "Install 'fwupd' to get updates for BIOS, SSDs, docks, mice and more.":
        "Installera 'fwupd' för att få uppdateringar till BIOS, SSD:er, dockor, möss med mera.",
    "Install fwupd": "Installera fwupd", "Installs the firmware update service.": "Installerar tjänsten för firmware-uppdateringar.",
    "Firmware is up to date": "Firmware är uppdaterad",
    "Checked with LVFS, the Linux firmware service used by Dell, Lenovo, HP, Logitech and others.":
        "Kollat mot LVFS, Linux firmware-tjänst som Dell, Lenovo, HP, Logitech med flera använder.",
    "Refresh list": "Uppdatera listan", "Open Firmware app": "Öppna Firmware-appen", "Update firmware": "Uppdatera firmware",
    "Don't turn off the computer or unplug anything while it updates. Some updates finish after a restart.":
        "Stäng inte av datorn eller dra ur något medan den uppdaterar. Vissa uppdateringar blir klara efter omstart.",
    "{} firmware update(s) available": "{} firmware-uppdatering(ar) finns",
})
T["This card is older than GTX 16xx, so it needs NVIDIA's legacy driver. Search your distro's wiki for \"NVIDIA legacy driver\"."] = \
    "Kortet är äldre än GTX 16xx och behöver NVIDIAs äldre drivrutin (legacy). Sök på \"NVIDIA legacy driver\" i din distros wiki."
T.update({
    # yesterday
    "It worked yesterday": "Det fungerade igår", "See what changed and undo it": "Se vad som ändrats och backa",
    "Installs the version you had before: {}.": "Installerar versionen du hade innan: {}.",
    "The next system update will install the new version again, so wait with updating until the problem is fixed.":
        "Nästa systemuppdatering installerar den nya versionen igen, så vänta med att uppdatera tills felet är fixat.",
    "Go back": "Backa", "The system was updated but not restarted": "Systemet uppdaterades men startades inte om",
    "The running kernel's drivers were replaced. New USB devices, sound or Wi-Fi may stop working until you restart.":
        "Drivrutinerna för den körande kerneln byttes ut. Nya USB-enheter, ljud eller Wi-Fi kan sluta fungera tills du startar om.",
    "Restart now": "Starta om nu", "Restarts the computer. Save your work first.": "Startar om datorn. Spara ditt arbete först.",
    "Restart to finish updating": "Starta om för att slutföra uppdateringen",
    "Updated since you last started the computer: {}": "Uppdaterat sedan datorn startades: {}",
    "Update history isn't supported on this distro yet": "Uppdateringshistorik stöds inte på den här distron än",
    "Nothing was updated in the last {} days": "Inget uppdaterades de senaste {} dagarna",
    "So an update probably isn't the cause.": "Så en uppdatering är troligen inte orsaken.",
    "{} updated: {} → {}": "{} uppdaterad: {} → {}", "{} installed ({})": "{} installerad ({})",
    "{} removed": "{} borttagen", "{} changed to {}": "{} ändrad till {}",
    "{} change(s) in the last {} days – latest {}": "{} ändring(ar) de senaste {} dagarna – senast {}",
    "Important ones are listed below. If something broke right after an update, press Go back on the likely one.":
        "De viktiga listas nedan. Gick något sönder direkt efter en uppdatering – tryck Backa på den troliga.",
    "Only smaller programs were updated.": "Bara mindre program uppdaterades.",
    "…and {} smaller update(s)": "…och {} mindre uppdatering(ar)",
    # games
    "Game won't start": "Spel startar inte", "Crashes, black screen, slow games": "Kraschar, svart skärm, sega spel",
    "Saved in {} so it stays after a restart. Delete that file to undo.":
        "Sparas i {} så det gäller efter omstart. Ta bort filen för att ångra.",
    "No Steam game closed right after starting this week": "Inget Steam-spel stängdes direkt efter start den här veckan",
    "Closed after {:.0f} seconds – it probably crashed while starting. Try another Proton version: right-click the game → Properties → Compatibility.":
        "Stängdes efter {:.0f} sekunder – kraschade troligen vid start. Prova en annan Proton-version: högerklicka spelet → Egenskaper → Kompatibilitet.",
    "What works for others: https://www.protondb.com/app/{}": "Vad som funkar för andra: https://www.protondb.com/app/{}",
    "{} crashed at start ({}×)": "{} kraschade vid start ({}×)",
    "{} crashed {} time(s) this week": "{} kraschade {} gång(er) den här veckan",
    "A Windows game (through Wine/Proton) crashed. Updating the game or trying another Proton/Wine version often helps.":
        "Ett Windows-spel (via Wine/Proton) kraschade. Att uppdatera spelet eller prova en annan Proton/Wine-version brukar hjälpa.",
    "Can't test Vulkan": "Kan inte testa Vulkan", "Install '{}' to let the app test graphics.": "Installera '{}' så appen kan testa grafiken.",
    "Vulkan doesn't work": "Vulkan fungerar inte",
    "Almost all Windows games on Linux need Vulkan. Check the graphics driver under Drivers & firmware.":
        "Nästan alla Windows-spel på Linux behöver Vulkan. Kolla grafikdrivrutinen under Drivrutiner & firmware.",
    "Games would run on the processor, not the graphics card": "Spel skulle köras på processorn, inte grafikkortet",
    "Vulkan only found software rendering (llvmpipe). Install the graphics driver.":
        "Vulkan hittade bara mjukvarurendering (llvmpipe). Installera grafikdrivrutinen.",
    "Vulkan works: {}": "Vulkan fungerar: {}", "32-bit graphics driver is installed": "32-bitars grafikdrivrutin är installerad",
    "32-bit graphics driver is missing": "32-bitars grafikdrivrutin saknas",
    "Steam and many games need it, or they won't start.": "Steam och många spel behöver den, annars startar de inte.",
    "Install": "Installera", "Installs {} from the official repositories.": "Installerar {} från de officiella förråden.",
    "Memory map limit is high enough for big games": "Minnesgränsen räcker för stora spel",
    "Memory map limit is low ({})": "Minnesgränsen är låg ({})",
    "Some big games (for example CS2, Hogwarts Legacy, Star Citizen) crash with a low limit.":
        "Vissa stora spel (t.ex. CS2, Hogwarts Legacy, Star Citizen) kraschar med en låg gräns.",
    "Raise limit": "Höj gränsen", "Raises vm.max_map_count to 1048576, the same as SteamOS uses.":
        "Höjer vm.max_map_count till 1048576, samma som SteamOS.",
    "No split-lock slowdowns": "Inga split-lock-inbromsningar",
    "Games are being slowed down on purpose (split lock)": "Spel bromsas med flit (split lock)",
    "Linux pauses programs that do 'split locks'. Some games do it all the time and run at half speed. Seen from: {}":
        "Linux pausar program som gör 'split locks'. Vissa spel gör det hela tiden och går i halv fart. Sett från: {}",
    "Stop the slowdown": "Stoppa inbromsningen", "Turns off the split-lock pause, like SteamOS does.":
        "Stänger av split-lock-pausen, precis som SteamOS.",
    "Open-file limit is low ({})": "Gränsen för öppna filer är låg ({})",
    "Wine/Proton's 'esync' needs a high limit. Most distros fixed this – update your system.":
        "Wine/Protons 'esync' behöver en hög gräns. De flesta distar har fixat det – uppdatera systemet.",
    "GameMode is installed": "GameMode är installerat", "GameMode isn't installed": "GameMode är inte installerat",
    "GameMode gives games full CPU power while they run.": "GameMode ger spel full processorkraft medan de körs.",
    "Installs GameMode from the official repositories.": "Installerar GameMode från de officiella förråden.",
})
