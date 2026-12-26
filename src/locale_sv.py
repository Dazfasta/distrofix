"""Svenska."""
T = {
    # app
    "What's wrong?": "Vad krånglar?",
    "Pick a problem. The app checks your computer and shows what to do – no terminal needed.":
        "Välj ett problem. Appen kontrollerar datorn och visar vad som ska göras – ingen terminal behövs.",
    "Describe it, e.g. \"no sound in Discord\"…": "Beskriv det, t.ex. \"inget ljud i Discord\"…",
    "Check again": "Kolla igen", "Checking your computer…": "Kollar datorn…",
    "Found {} problem(s)": "Hittade {} problem", "Everything looks fine": "Allt ser bra ut",
    "Press a button to fix it. Nothing changes until you do.":
        "Tryck på en knapp för att fixa. Inget ändras förrän du gör det.",
    "Command:": "Kommando:", "This needs your password.": "Det här kräver ditt lösenord.",
    "Cancel": "Avbryt", "That didn't work": "Det gick inte", "Unknown error": "Okänt fel", "OK": "OK",
    "Could not run a check": "En kontroll kunde inte köras",
    "pkexec is missing, so admin fixes can't run.": "pkexec saknas, så åtgärder som kräver administratör kan inte köras.",
    # sound
    "No sound": "Inget ljud", "Speakers, headset, microphone": "Högtalare, headset, mikrofon",
    "Restart sound": "Starta om ljudet",
    "Restarts the sound system. Sound cuts out for a second.":
        "Startar om ljudsystemet. Ljudet försvinner en sekund.",
    "PipeWire tools are not installed": "PipeWire-verktygen är inte installerade",
    "Your system has no 'wpctl', so it probably doesn't use PipeWire. Most modern distros use PipeWire for sound.":
        "Systemet saknar 'wpctl', så det använder troligen inte PipeWire. De flesta moderna distributioner använder PipeWire.",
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
    "Installed from your distro's official repositories.": "Installeras från din distributions officiella förråd.",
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
    "Kortet är äldre än GTX 16xx och behöver NVIDIAs äldre drivrutin (legacy). Sök på \"NVIDIA legacy driver\" i din distributions wiki."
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
    "Update history isn't supported on this distro yet": "Uppdateringshistorik stöds inte på den här distributionen än",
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
    "What works for others: https://www.protondb.com/app/{}": "Vad som fungerar för andra: https://www.protondb.com/app/{}",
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
        "Wine/Protons 'esync' behöver en hög gräns. De flesta distributioner har fixat det – uppdatera systemet.",
    "GameMode is installed": "GameMode är installerat", "GameMode isn't installed": "GameMode är inte installerat",
    "GameMode gives games full CPU power while they run.": "GameMode ger spel full processorkraft medan de körs.",
    "Installs GameMode from the official repositories.": "Installerar GameMode från de officiella förråden.",
})
T.update({
    "A firewall blocks other computers from reaching yours. Turn it on, especially on public Wi-Fi.": "En brandvägg hindrar andra datorer från att nå din. Slå på den, särskilt på offentligt Wi-Fi.",
    "Add one in Settings → Printers. Most network printers are found automatically.": "Lägg till en i Inställningar → Skrivare. De flesta nätverksskrivare hittas automatiskt.",
    "Anti-cheat games": "Anti-cheat-spel", "BIOS {} ({})": "BIOS {} ({})", "Black screen after sleep": "Svart skärm efter vila",
    "Bluetooth is blocked (airplane mode)": "Bluetooth är blockerat (flygläge)", "Bluetooth is on ({} connected)": "Bluetooth är på ({} anslutna)",
    "Bluetooth is turned off": "Bluetooth är avstängt", "Check everything": "Kolla allt",
    "Check the cable or pick a Wi-Fi network in the top bar.": "Kolla sladden eller välj ett Wi-Fi-nätverk i övre listen.",
    "Clears Windows' 'not closed properly' flag. Only do this if Windows is shut down, not hibernated.": "Rensar Windows flagga 'inte korrekt stängd'. Gör bara detta om Windows är avstängt, inte i viloläge.",
    "Coming from Windows": "Från Windows", "Connected, but websites can't be found (DNS)": "Ansluten, men webbsidor hittas inte (DNS)",
    "Couldn't check anti-cheat games (no internet)": "Kunde inte kolla anti-cheat-spel (inget internet)", "Find update": "Hitta uppdatering",
    "Firewall is off": "Brandväggen är av", "Firewall is on": "Brandväggen är på", "Fix sleep": "Fixa viloläget",
    "Fortnite and other EAC games": "Fortnite och andra EAC-spel", "Hotels, trains and cafés often show a login page first.": "Hotell, tåg och kaféer visar ofta en inloggningssida först.",
    "IOMMU is in passthrough mode": "IOMMU är i passthrough-läge", "IOMMU is off": "IOMMU är av", "IOMMU is on": "IOMMU är på",
    "Install 'ufw' (or your distro's firewall) if you use public Wi-Fi.": "Installera 'ufw' (eller din distributions brandvägg) om du använder offentligt Wi-Fi.",
    "Install Timeshift": "Installera Timeshift", "Install {}": "Installera {}",
    "Installs Timeshift. Open it afterwards to pick where snapshots go.": "Installerar Timeshift. Öppna det efteråt och välj var ögonblicksbilderna sparas.",
    "Installs all updates. It can take a few minutes – don't turn off the computer. Restart afterwards if the kernel or drivers were updated.": "Installerar alla uppdateringar. Det kan ta några minuter – stäng inte av datorn. Starta om efteråt om kernel eller drivrutiner uppdaterades.",
    "Installs from Flathub, the Linux app store.": "Installeras från Flathub, Linux appbutik.", "Instead of {}: {}": "I stället för {}: {}",
    "Internet & Bluetooth": "Internet & Bluetooth", "Internet works": "Internet fungerar",
    "It turns on by itself when Linux starts with Secure Boot.": "Det slås på av sig självt när Linux startar med Secure Boot.",
    "Kernel lockdown is off": "Kernel lockdown är av", "Kernel lockdown is on": "Kernel lockdown är på",
    "Linux anti-cheat needs UEFI mode. This means reinstalling – not something to change lightly.": "Linux anti-cheat kräver UEFI-läge. Det innebär ominstallation – inget man ändrar i en handvändning.",
    "Many run with Bottles or Wine. Check first at appdb.winehq.org.": "Många fungerar med Bottles eller Wine. Kolla först på appdb.winehq.org.",
    "NVIDIA is set up for sleep": "NVIDIA är inställt för viloläge", "NVIDIA isn't set up for sleep": "NVIDIA är inte inställt för viloläge",
    "Need a program that only exists for Windows?": "Behöver du ett program som bara finns till Windows?", "Needed if you want to print.": "Behövs om du vill skriva ut.",
    "No TPM 2.0 chip found": "Inget TPM 2.0-chip hittades", "No firewall installed": "Ingen brandvägg installerad", "No internet": "Inget internet",
    "No printer is set up": "Ingen skrivare är inställd", "No problems found.": "Inga problem hittades.", "No system snapshots": "Inga ögonblicksbilder av systemet",
    "None of your Steam games is blocked by anti-cheat": "Inget av dina Steam-spel blockeras av anti-cheat",
    "Not covered by LVFS – updates come from the manufacturer.": "Finns inte på LVFS – uppdateringar kommer från tillverkaren.",
    "Open": "Öppna", "Open login page": "Öppna inloggningssidan",
    "Others can log in over the network with your password. Turn it off if you don't use it.": "Andra kan logga in över nätverket med ditt lösenord. Stäng av det om du inte använder det.",
    "Printer is paused: {}": "Skrivaren är pausad: {}", "Printer ready: {}": "Skrivaren är redo: {}", "Read more": "Läs mer",
    "Remote login (SSH) is on": "Fjärrinloggning (SSH) är på", "Remove 'iommu=pt' from the kernel options.": "Ta bort 'iommu=pt' från kernelns startval.",
    "Restart network": "Starta om nätverket", "Restarting the network usually fixes it.": "Att starta om nätverket brukar lösa det.", "Resume": "Återuppta",
    "Safety & updates": "Säkerhet & uppdateringar", "Search": "Sök", "Secure Boot is off": "Secure Boot är av", "Secure Boot is on": "Secure Boot är på",
    "Sleep & wake": "Vila & väckning",
    "Snapshots let you roll the whole system back if an update breaks it. Timeshift is the easiest.": "Med ögonblicksbilder kan du backa hela systemet om en uppdatering förstör något. Timeshift är enklast.",
    "Some bärbara datorer have a Wi-Fi key or switch – it may also be blocked in software.": "Vissa bärbara datorer har en Wi-Fi-knapp eller -brytare – det kan också vara blockerat i mjukvaran.",
    "Start it": "Starta den", "System is up to date": "Systemet är uppdaterat", "System snapshots are available ({})": "Ögonblicksbilder finns ({})",
    "TPM 2.0 chip found": "TPM 2.0-chip hittat",
    "Tells the NVIDIA driver to save graphics memory before sleeping and turns on NVIDIA's sleep helpers. Restart afterwards.": "Får NVIDIA-drivrutinen att spara grafikminnet innan vila och slår på NVIDIAs vilohjälpare. Starta om efteråt.",
    "The Bluetooth service isn't running": "Bluetooth-tjänsten körs inte", "The computer starts in old BIOS mode": "Datorn startar i gammalt BIOS-läge",
    "The game's anti-cheat blocks Linux. This can't be fixed on your side – only the game's makers can allow it.": "Spelets anti-cheat blockerar Linux. Det går inte att fixa hos dig – bara spelets tillverkare kan tillåta det.",
    "The last sleep had errors": "Senaste viloläget hade fel", "The network service isn't running": "Nätverkstjänsten körs inte",
    "The printing service isn't running": "Utskriftstjänsten körs inte",
    "This version is known to wear out or break the drive. Update to {} or newer with the manufacturer's tool now, and back up first.": "Den här versionen är känd för att slita ut eller förstöra disken. Uppdatera till {} eller nyare med tillverkarens verktyg nu – säkerhetskopiera först.",
    "Turn it on in the BIOS (Intel: VT-d, AMD: IOMMU / AMD-Vi).": "Slå på det i BIOS (Intel: VT-d, AMD: IOMMU / AMD-Vi).",
    "Turn it on in the BIOS (often under Boot → Secure Boot). Linux must be signed first, or the computer won't start – do this step last.": "Slå på det i BIOS (ofta under Boot → Secure Boot). Linux måste signeras först, annars startar inte datorn – gör detta steg sist.",
    "Turn off": "Stäng av", "Turn on": "Slå på", "Turn on TPM in the BIOS (Intel: PTT, AMD: fTPM).": "Slå på TPM i BIOS (Intel: PTT, AMD: fTPM).",
    "Turns on the firewall. Games, Steam and browsing keep working.": "Slår på brandväggen. Spel, Steam och surf fortsätter fungera.",
    "Unlock": "Lås upp", "Update now": "Uppdatera nu", "Updates fix security holes and bugs.": "Uppdateringar täpper till säkerhetshål och fixar buggar.",
    "Updates, firewall, backups": "Uppdateringar, brandvägg, säkerhetskopior", "Wi-Fi is on": "Wi-Fi är på",
    "Wi-Fi is switched off (airplane mode or a key)": "Wi-Fi är avslaget (flygläge eller en knapp)", "Wi-Fi is turned off": "Wi-Fi är avstängt",
    "Wi-Fi, Bluetooth, printer": "Wi-Fi, Bluetooth, skrivare",
    "Windows 'Fast Startup' leaves the drive half-closed, so Linux only opens it read-only. Best fix: in Windows, turn off Fast Startup (Control Panel → Power Options) and shut down normally. Quick fix: clear the flag here.": "Windows 'Snabbstart' lämnar disken halvstängd, så Linux öppnar den bara skrivskyddad. Bästa fixen: stäng av Snabbstart i Windows (Kontrollpanelen → Energialternativ) och stäng av normalt. Snabbfix: rensa flaggan här.",
    "Windows drive {} ({}) isn't open": "Windows-disken {} ({}) är inte öppnad", "Windows drive {} is open at {}": "Windows-disken {} är öppnad i {}",
    "Without this, the screen often stays black or glitchy after waking up.": "Utan detta blir skärmen ofta svart eller konstig efter vila.",
    "Won't work on Linux (anti-cheat): {}": "Fungerar inte på Linux (anti-cheat): {}", "You need to log in to this network": "Du måste logga in på det här nätverket",
    "Your BIOS is in Setup Mode, so new keys can be added.": "Ditt BIOS är i Setup Mode, så nya nycklar kan läggas till.",
    "Your BIOS is over two years old. Newer versions fix bugs and security holes.": "Ditt BIOS är över två år gammalt. Nyare versioner fixar buggar och säkerhetshål.",
    "Your disk (btrfs) supports instant snapshots.": "Din disk (btrfs) klarar snabba ögonblicksbilder.",
    "{} has dangerous firmware ({})": "{} har farlig firmware ({})", "{} is locked by Windows": "{} är låst av Windows",
    "{} update(s) waiting": "{} uppdatering(ar) väntar", "{}: firmware {}": "{}: firmware {}",
})
T.update({
    "{} problem(s) found": "{} problem hittades", "Open {} to fix them.": "Öppna {} för att fixa dem.",
    "Starting…": "Startar…", "Details": "Detaljer", "Close": "Stäng", "Done": "Klart", "Failed": "Misslyckades",
    "Finished.": "Färdigt.", "Settings": "Inställningar", "About {}": "Om {}", "Menu": "Meny",
    "This takes a few seconds.": "Det tar några sekunder.",
    "press a button to fix it. Nothing changes until you do.": "tryck på en knapp för att fixa. Inget ändras förrän du gör det.",
    "Fixed": "Fixat", "General": "Allmänt", "Appearance": "Utseende", "Follow the device": "Följ enheten",
    "On": "På", "Off": "Av", "Dark mode": "Mörkt läge", "Language": "Språk",
    "Restart the app to change language": "Starta om appen för att byta språk", "Restart": "Starta om",
    "Background check": "Bakgrundskoll",
    "Once a day the app checks your computer quietly and sends a notification only if something is wrong.":
        "En gång om dagen kollar appen datorn i tysthet och skickar en notis bara om något är fel.",
    "Check every day": "Kolla varje dag", "Fixes common Linux problems with one click.": "Fixar vanliga Linux-problem med ett klick.",
})
T.update({
    "Automatic BIOS updates for {} aren't supported yet.": "Automatiska BIOS-uppdateringar för {} stöds inte än.",
    "BIOS is up to date ({})": "BIOS är uppdaterat ({})", "BIOS {} → {}": "BIOS {} → {}",
    "Bottles runs many Windows programs – just pick the .exe.": "Bottles kör många Windows-program – välj bara .exe-filen.",
    "Checked with {} just now.": "Kollat hos {} nyss.", "Checking: {}": "Kollar: {}", "Copying…": "Kopierar…",
    "Couldn't check for a new BIOS (no internet?)": "Kunde inte kolla efter nytt BIOS (inget internet?)",
    "Done ✓": "Klart ✓", "Download": "Ladda ner", "Downloaded and verified ✓": "Nedladdat och kontrollerat ✓",
    "Downloading… {}": "Laddar ner… {}", "Erase and use": "Radera och använd", "Erase {}?": "Radera {}?",
    "Everything on this USB stick ({}) will be deleted so the BIOS can read it.": "Allt på USB-stickan ({}) raderas så att BIOS kan läsa den.",
    "Failed: {}": "Misslyckades: {}", "Format and use": "Formatera och använd", "Formatting…": "Formaterar…",
    "I'll do it later": "Jag gör det senare", "Install Bottles": "Installera Bottles",
    "Leave the USB stick in. Press the button – the computer restarts straight into the BIOS. There: Tool → EZ Flash → pick {}.\n\nDon't turn the computer off while it flashes (about 3 minutes).":
        "Låt USB-stickan sitta kvar. Tryck på knappen – datorn startar om direkt in i BIOS. Där: Tool → EZ Flash → välj {}.\n\nStäng inte av datorn medan den uppdaterar (cirka 3 minuter).",
    "New BIOS available: {} → {}": "Nytt BIOS finns: {} → {}", "Plug in a USB stick": "Sätt i en USB-sticka",
    "Ready to download {}": "Redo att ladda ner {}", "Ready to install": "Redo att installera", "Released {}.": "Släppt {}.",
    "Restart into BIOS": "Starta om till BIOS", "Restart now?": "Starta om nu?",
    "Save your work first. Open programs will close.": "Spara ditt arbete först. Öppna program stängs.",
    "The BIOS file goes on a USB stick. Any small stick works.": "BIOS-filen läggs på en USB-sticka. Vilken liten sticka som helst fungerar.",
    "Try again": "Försök igen", "USB stick": "USB-sticka", "Update BIOS": "Uppdatera BIOS", "Use this": "Använd den här",
    "Waiting for a USB stick…": "Väntar på en USB-sticka…",
    "You can pick it in the boot menu if an update breaks something.": "Du kan välja den i startmenyn om en uppdatering förstör något.",
    "Your system keeps the previous version automatically": "Systemet sparar förra versionen automatiskt",
    "{}: firmware {} – no known problems": "{}: firmware {} – inga kända problem",
    "not formatted": "inte formaterad",
})
T["Windows drive and programs"] = "Windows-disk och program"
T.update({"Other speakers / headphones": "Andra högtalare / hörlurar", "Other microphone": "Annan mikrofon"})
T.update({"{} updated to {}": "{} uppdaterades till {}", "Installs the previous version of {}.": "Installerar förra versionen av {}."})
T.update({
    "A firewall blocks other computers from reaching yours, especially on public Wi-Fi.": "En brandvägg hindrar andra datorer från att nå din, särskilt på publikt Wi-Fi.",
    "A small tool is needed to test Vulkan.": "Ett litet verktyg behövs för att testa Vulkan.",
    "Add printer": "Lägg till skrivare", "Can't test graphics yet": "Kan inte testa grafiken än",
    "Close {}": "Stäng {}", "Closes {}. Anything unsaved in it is lost.": "Stänger {}. Det som inte är sparat i den försvinner.",
    "Install and turn on": "Installera och slå på",
    "Installs the firewall 'ufw' and turns it on. Games, Steam and browsing keep working.": "Installerar brandväggen 'ufw' och slår på den. Spel, Steam och surfande fungerar som vanligt.",
    "Most network printers are found automatically.": "De flesta nätverksskrivare hittas automatiskt.",
    "Restarts the computer straight into the BIOS settings. Save your work first.": "Startar om datorn direkt in i BIOS-inställningarna. Spara ditt arbete först.",
    "Xbox controllers over Bluetooth need the 'xpadneo' driver for vibration. With a USB cable, vibration works without it.": "Xbox-kontroller via Bluetooth behöver drivrutinen 'xpadneo' för vibration. Med USB-kabel fungerar vibrationen utan den.",
})
T.update({
    "Just installed Linux": "Nyinstallerat Linux",
    "Everything people usually do in the terminal": "Allt man brukar göra i terminalen",
    "App store (Flathub) is on": "Appbutiken (Flathub) är på",
    "The big app store (Flathub) is off": "Den stora appbutiken (Flathub) är av",
    "Most Linux apps – Discord, Spotify, OBS, Steam – are on Flathub.": "De flesta Linux-appar – Discord, Spotify, OBS, Steam – finns på Flathub.",
    "Video and music formats are installed": "Video- och musikformat är installerade",
    "Some videos and music won't play": "Vissa videor och låtar går inte att spela",
    "Formats like MP4 (H.264) and MP3 need extra codecs that most distros leave out.": "Format som MP4 (H.264) och MP3 behöver extra codecs som de flesta distributioner inte har med.",
    "Install codecs": "Installera codecs", "Installs the missing video and music formats.": "Installerar de video- och musikformat som saknas.",
    "Steam is installed": "Steam är installerat", "Steam isn't installed": "Steam är inte installerat",
    "Thousands of Windows games run on Linux through Steam.": "Tusentals Windows-spel fungerar på Linux via Steam.",
    "Install Steam": "Installera Steam",
    "32-bit programs can be installed": "32-bitarsprogram kan installeras",
    "32-bit programs can't be installed": "32-bitarsprogram kan inte installeras",
    "Steam and Wine need them.": "Steam och Wine behöver dem.",
    "Turns on the 'multilib' repository in /etc/pacman.conf.": "Slår på paketkällan 'multilib' i /etc/pacman.conf.",
    "Windows and Linux agree on the time": "Windows och Linux visar samma tid",
    "Windows will show the wrong time": "Windows kommer att visa fel tid",
    "Windows and Linux store the clock differently, so Windows is hours off after you've used Linux.": "Windows och Linux sparar klockan olika, så Windows visar fel med flera timmar efter att du använt Linux.",
    "Fix the clock": "Fixa klockan", "Makes Linux store the time the way Windows does.": "Får Linux att spara tiden som Windows gör.",
    "SSD upkeep is on": "SSD-underhåll är på", "SSD upkeep is off": "SSD-underhåll är av",
    "Without it the SSD slowly gets slower.": "Utan det blir SSD:n långsamt segare.", "Tidies the SSD once a week.": "Städar SSD:n en gång i veckan.",
    "Memory overflow (swap) is set up": "Extraminne (swap) är inställt",
    "No swap – programs can crash when memory runs out": "Ingen swap – program kan krascha när minnet tar slut",
    "Compressed memory (zram) gives extra room without using the disk.": "Komprimerat minne (zram) ger extra utrymme utan att använda disken.",
    "Sets up compressed memory (zram), half the size of your RAM.": "Ställer in komprimerat minne (zram), halva storleken av ditt RAM.",
})
T.update({"Help make Distrofix better": "Hjälp till att göra Distrofix bättre", "Send feedback": "Lämna feedback",
          "Tell us what's missing or what didn't work": "Berätta vad som saknas eller inte fungerade",
          "Donate": "Donera", "Distrofix is free – a small gift keeps it going": "Distrofix är gratis – en liten gåva hjälper appen att leva vidare"})
T.update({
    "Distrofix {} is available": "Distrofix {} finns",
    "Update": "Uppdatera",
    "Downloads and installs the new version. Your settings are kept.": "Laddar ner och installerar den nya versionen. Dina inställningar finns kvar.",
    "Updating Distrofix…": "Uppdaterar Distrofix…",
    "Downloading…": "Laddar ner…",
    "Installing…": "Installerar…",
    "Update failed": "Uppdateringen misslyckades",
    "Nothing was changed. Try again later.": "Inget ändrades. Försök igen senare.",
    "Version {}": "Version {}",
    "Up to date": "Senaste versionen",
    "Check for updates": "Sök efter uppdateringar",
    "Checking…": "Kollar…",
    "Asks GitHub right now if there is a newer Distrofix": "Frågar GitHub direkt om det finns en nyare Distrofix",
})
T.update({
    "Free and open, and comes with most distros.": "Gratis och fri, och följer med de flesta distributioner.",
    "Looks like Microsoft Office and opens Word and PowerPoint files best.": "Ser ut som Microsoft Office och öppnar Word- och PowerPoint-filer bäst.",
})
T.update({
    'Report a problem': 'Rapportera ett problem',
    'Something is still wrong? Sends your system info along. You see everything before it is sent.': 'Är något fortfarande fel? Din systeminfo skickas med. Du ser allt innan det skickas.',
    'Sends your system info along. You see everything before it is sent.': 'Din systeminfo skickas med. Du ser allt innan det skickas.',
    'Still not working? Report a problem': 'Fungerar det fortfarande inte? Rapportera problemet',
})
T.update({
    'zswap and zram are both on': 'zswap och zram är båda på',
    'Memory gets compressed twice, which wastes processor time. With zram, zswap should be off.': 'Minnet komprimeras två gånger, vilket slösar processorkraft. Med zram ska zswap vara av.',
    'Turn off zswap': 'Stäng av zswap',
    'Turns zswap off now and at every start (/etc/tmpfiles.d/zswap.conf).': 'Stänger av zswap nu och vid varje start (/etc/tmpfiles.d/zswap.conf).',
    'Compressed swap cache (zswap) is on': 'Komprimerad swap-cache (zswap) är på',
    'Swap writes straight to the disk': 'Swap skriver direkt till disken',
    'zswap compresses memory before it goes to the swap on your disk – faster, and easier on the SSD.': 'zswap komprimerar minnet innan det hamnar i swap på disken – snabbare och skonsammare mot SSD:n.',
    'Turns zswap on now and at every start (/etc/tmpfiles.d/zswap.conf).': 'Slår på zswap nu och vid varje start (/etc/tmpfiles.d/zswap.conf).',
})
T.update({
    '{} is in headset mode – the sound is muffled': '{} är i headsetläge – ljudet låter burkigt',
    "Bluetooth headsets switch to a low-quality mode while their microphone is in use (calls, Discord). High quality turns the headset's microphone off until you switch back.": 'Bluetooth-headset byter till ett sämre läge när mikrofonen används (samtal, Discord). Hög kvalitet stänger av headsetets mikrofon tills du byter tillbaka.',
    'High quality': 'Hög kvalitet',
    '{}: high-quality Bluetooth sound': '{}: Bluetooth-ljud i hög kvalitet',
    '{} is turned off': '{} är avstängt',
    'That is why no sound comes out of it (HDMI, USB headsets and docks are often off).': 'Därför kommer inget ljud ut ur det (HDMI, USB-headset och dockor är ofta avstängda).',
    'Two sound systems are fighting': 'Två ljudsystem krockar',
    'The old PulseAudio runs next to PipeWire, so programs lose their sound or pick the wrong one.': 'Gamla PulseAudio körs bredvid PipeWire, så program tappar ljudet eller väljer fel enhet.',
    'Turn off PulseAudio': 'Stäng av PulseAudio',
    'Turns the old PulseAudio off for good, so only PipeWire plays sound.': 'Stänger av gamla PulseAudio för gott, så att bara PipeWire spelar ljud.',
    'Your sound chip needs firmware': 'Ditt ljudchip behöver firmware',
    'Newer bärbara datorer have no sound until this small driver file (SOF) is installed. Restart the computer afterwards.': 'Nyare bärbara datorer har inget ljud förrän den här lilla drivrutinsfilen (SOF) är installerad. Starta om datorn efteråt.',
})
T.update({'Undo': 'Ångra'})
T.update({
    'What is good, what is wrong, or what do you miss?': 'Vad är bra, vad är fel, eller vad saknar du?',
    'Email or Discord, if you want an answer (optional)': 'Mejl eller Discord, om du vill ha svar (frivilligt)',
    'Also sent: {}': 'Skickas med: {}',
    'Send': 'Skicka',
    'Thank you! Your feedback has been sent': 'Tack! Din feedback är skickad',
    "Couldn't send – check your internet connection": 'Kunde inte skicka – kontrollera internet',
    'The volume slider is stronger at low levels': 'Volymreglaget är starkare på låga nivåer',
    'Put back': 'Ändra tillbaka',
    'The volume slider works as it did before. The sound is gone for a few seconds.': 'Volymreglaget fungerar som förut igen. Ljudet försvinner några sekunder.',
    'Almost silent at low volume?': 'Nästan tyst på låg volym?',
    'Linux turns the sound down more than Windows does, so 20% can seem silent. This makes the low part of the slider stronger. 100% stays as loud as it is now, and nothing extra is installed.': 'Linux sänker ljudet mer än Windows, så 20 % kan låta som avstängt. Det här gör den låga delen av reglaget starkare. 100 % är lika högt som nu, och inget extra installeras.',
    'Make it stronger': 'Gör det starkare',
    'Changes the volume slider for {}. It sounds as loud as now, but the slider shows a lower number. The sound is gone for a few seconds.': 'Ändrar volymreglaget för {}. Det låter lika högt som nu, men reglaget visar en lägre siffra. Ljudet försvinner några sekunder.',
})
