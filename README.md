# Mac Fan Control for Linux

**English** | [العربية](README.ar.md)

A temperature monitor and fan controller for **Intel Macs running Linux**.
The idea comes from Macs Fan Control on macOS: a window listing the fans and sensors, two control buttons
(Auto / Custom), and a small indicator in the top bar.

![Main window](docs/main-window.png)

## Features

- **Live monitoring:** the speed of every fan with its minimum and maximum, and all the Mac's temperature sensors
  with readable names (CPU cores, graphics card, battery, palm rest and more).
- **Three control modes:**
  - **Auto:** the Mac drives the fans itself, as it does from the factory.
  - **Constant RPM:** pick a speed with a slider.
  - **CPU temperature:** set three temperatures (low, medium, high) and the fans follow them.
- **Top bar indicator:** CPU temperature, GPU temperature and fan speed in two small lines.
- **Safety in constant mode:** if the CPU reaches 90 °C the fans go to full speed until it cools down, even when the app is closed.
- **Remembers your choice:** the mode survives reboots and sleep.
- **English and Arabic interface**, including right-to-left layout.

| "Custom" dialog | Top bar indicator |
|---|---|
| ![Custom dialog](docs/custom-dialog.png) | ![Indicator](docs/indicator.png) |

Arabic interface:

![Arabic interface](docs/main-window-ar.png)

## Supported computers

Intel Macs supported by the Linux `applesmc` driver, on Ubuntu 24.04 or later and similar systems.
Full details, including what was actually tested and what is only expected to work, are in
[COMPATIBILITY.md](COMPATIBILITY.md).

Quick check for your computer:

```bash
ls /sys/devices/platform/applesmc.768/fan1_input && echo "supported"
```

Not supported: Apple Silicon Macs (M1 and later), Macs with the T2 chip, and non-Mac computers.

## Install

The whole app is **one package**: `dist/mac-fan-control_1.0.1_all.deb`. Installing it pulls in everything it needs
(mbpfan and the interface libraries) from your system's repositories, so an internet connection is required.

### Option 1: the install script (recommended)

Download the project from GitHub and run the install script:

```bash
git clone https://github.com/amjadss/mac-fan-control-for-linux.git
cd mac-fan-control-for-linux
sudo bash install.sh
```

The script checks that the computer is supported, then installs the package and its dependencies.
If `git` is not installed: `sudo apt install git`.

### Option 2: the package directly

Download only the package file and install it:

```bash
wget https://github.com/amjadss/mac-fan-control-for-linux/raw/main/dist/mac-fan-control_1.0.1_all.deb
sudo apt install ./mac-fan-control_1.0.1_all.deb
```

This option does not check compatibility first; run the check from "Supported computers" before installing.

### After installing

1. Open **Mac Fan Control for Linux** from the applications menu.
2. Log out and back in once so the indicator appears in the top bar.

The starting mode after a first install: the fans follow the CPU temperature at 60 / 69 / 86 °C.

## Usage

- **Auto:** hands control back to the Mac.
- **Custom:** opens a dialog with two choices:
  - **Constant RPM value:** a fixed speed between the fans' minimum and maximum.
  - **Sensor-based value:** three temperatures:
    - **Low:** below it the fans stay at minimum speed.
    - **Medium:** above it the fans start speeding up.
    - **High:** at it the fans run at full speed.
- **Language:** from the menu button (☰) at the top of the window: System default, English or العربية.
  The change is immediate, and the indicator follows within seconds.
- **Indicator:** click it for the details and a button that opens the app.

Control applies to all fans together, and the temperature-based mode uses the CPU temperature.

Choosing temperatures below what the computer runs at when idle keeps the fans near full speed all the time.
The starting values (60 / 69 / 86) balance quietness and cooling.

## Uninstall

From inside the project folder:

```bash
sudo bash uninstall.sh
```

Or directly, from anywhere:

```bash
sudo apt remove mac-fan-control
```

Uninstalling hands the fans back to the Mac, stops the app's services and restores the original mbpfan configuration.
To also delete the saved settings: `sudo bash uninstall.sh --purge`.
To remove mbpfan, which was installed as a dependency: `sudo apt autoremove`.

## How it works

| Part | Path after install | Role |
|---|---|---|
| App | `/usr/bin/macfan-control` | The interface (GTK 4 and libadwaita); runs as a normal user |
| Indicator | `/usr/bin/macfan-indicator` | Top bar indicator; starts automatically at login |
| Helper | `/usr/sbin/macfan-helper` | The only part that runs as root; changes the fan mode |
| Constant speed service | `/usr/sbin/macfan-fixed` | Holds the chosen speed and applies the 90 °C protection |
| mbpfan | Package from the system repositories | Carries out the temperature-based mode |
| Saved state | `/etc/macfan-control.json` | The current mode |
| User language | `~/.config/mac-fan-control/config.json` | The language choice |

Reading (speeds and temperatures) is done straight from the system files under `/sys`, with no privileges.

### Permissions

Changing the fan mode does not ask the person sitting at the computer for a password. This is deliberate and limited:

- The permission covers a single tool (`macfan-helper`) through polkit.
- The tool accepts four commands only (auto, constant speed, temperature-based, re-apply the saved mode), validates
  every value and clamps it to the fans' own limits. The fans cannot be stopped through it.
- Inactive sessions and remote logins are asked to authenticate as an administrator.

## Build the package from source

On Ubuntu or Debian, from inside the project folder:

```bash
bash build-deb.sh
```

The result is in `dist/`. The version number is in the `VERSION` file.
The build script refuses any file that does not compile or that has Windows line endings.

## Project layout

```
src/        the app, the indicator, the helper, the constant speed service, and the shared module (reading and translation)
data/       service file, polkit permission, desktop launchers, icon
debian/     package metadata and the pre/post install and removal scripts
docs/       screenshots
dist/       the ready-made package
build-deb.sh        builds the package
install.sh          installs
uninstall.sh        uninstalls
COMPATIBILITY.md    compatibility list (COMPATIBILITY.ar.md in Arabic)
README.md           this page (README.ar.md in Arabic)
LICENSE             MIT license
```

## Troubleshooting

- **"No Mac fans found" when opening the app:** the `applesmc` driver is not loaded. Try `sudo modprobe applesmc`. If that fails, the computer is not supported.
- **The indicator does not appear:** log out and back in. On GNOME outside Ubuntu, install the "AppIndicator and KStatusNotifierItem Support" extension.
- **The indicator disappears when the screen is locked:** that is normal; it returns when you unlock.
- **The fans do not change in the temperature-based mode:** check that the service is running: `systemctl status mbpfan`.
- **To go straight back to the safe mode:** `sudo macfan-helper auto`.

## Developer

**Amjad Alsulaimani** (أمجد السليماني)

The project is open to anyone who wants to benefit from it: use it, adapt it to your own computer, or build on it.

## License

Licensed under the [MIT license](LICENSE): anyone may use, copy, modify and distribute it free of charge,
provided the license text and the copyright holder's name are kept, and with no warranty.

## Disclaimer

- The app works correctly on the developer's computer (MacBook Pro Mid 2012, `MacBookPro9,1`, Ubuntu 26.04), the only computer it has actually been tested on.
- It may need changes to work on other computers, including those listed as "expected" in the [compatibility list](COMPATIBILITY.md).
- The app is provided as is, with no warranty of any kind. The developer is not responsible for any damage, fault or outcome that results from using it. You use it entirely at your own risk.
- Fan control affects the computer's temperature. A low constant speed under heavy load raises the temperature; the 90 °C protection is a last line of defence, not a substitute for a sensible choice.
- This is an independent project, not affiliated with Apple or with the Macs Fan Control app (CrystalIDEA).
