# Compatibility — Mac Fan Control for Linux

**English** | [العربية](COMPATIBILITY.ar.md)

Mac Fan Control for Linux works on **Intel Macs** supported by the Linux `applesmc` driver.
The app has no model-specific settings: it reads the number of fans, their limits and the sensor names from the
computer itself.

> **Important:** the only computer the app has actually been tested on is the one in the "Tested" table.
> The other lists are based on `applesmc` and `mbpfan` supporting those computers, and have not been tested yet.
> If you try it on another computer, add the result here.

## Check your computer in 10 seconds

Run this in a terminal:

```bash
ls /sys/devices/platform/applesmc.768/fan1_input && echo "supported"
```

- If it prints `supported`: the computer has fans the app can control.
- If you get `No such file or directory`: try `sudo modprobe applesmc` and run the command again. If it still fails, the computer is not supported.

## Computers

### ✅ Tested

| Computer | Identifier | System | Result |
|---|---|---|---|
| MacBook Pro 15-inch, Mid 2012 | `MacBookPro9,1` | Ubuntu 26.04, GNOME 50, kernel 7.0 | Fully working: two fans, 35 sensors, all three modes, the indicator |

### 🟡 Expected to work (not tested)

Computers of the same generation or close to it, supported by `applesmc` and `mbpfan`:

| Family | Identifiers |
|---|---|
| MacBook Pro 13-inch, Mid 2012 | `MacBookPro9,2` |
| MacBook Pro Retina, 2012 – Early 2013 | `MacBookPro10,1`, `MacBookPro10,2` |
| MacBook Pro, 2011 | `MacBookPro8,1`, `MacBookPro8,2`, `MacBookPro8,3` |
| MacBook Pro Retina, 2013 – 2015 | `MacBookPro11,x`, `MacBookPro12,1` |
| MacBook Air, 2011 – 2017 | `MacBookAir4,x` to `MacBookAir7,x` |
| iMac, 2011 – 2017 | `iMac12,x` to `iMac18,x` |
| Mac mini, 2011 – 2014 | `Macmini5,x` to `Macmini7,1` |
| Mac Pro, 2009 – 2012 | `MacPro4,1`, `MacPro5,1` |

The general rule: any Intel Mac **without the T2 chip** that has the folder
`/sys/devices/platform/applesmc.768` with `fan*_input` files.

Find your computer's identifier with:

```bash
cat /sys/class/dmi/id/product_name
```

### ❌ Not supported

| Family | Reason |
|---|---|
| Apple Silicon Macs (M1 and later) | No `applesmc`; fan control works completely differently there |
| Macs with the T2 chip (2018 – 2020) | `applesmc` in the mainline kernel does not support them; they need the t2linux kernel, which was not tested |
| MacBook 12-inch (2015 – 2017) | No fans |
| Non-Mac computers | No Apple SMC |

## Operating systems

| System | Status | Notes |
|---|---|---|
| Ubuntu 26.04 | ✅ Tested | |
| Ubuntu 24.04 / 25.x | 🟡 Expected | GTK 4.14 and libadwaita 1.5 are enough |
| Linux Mint 22, Pop!_OS 24.04 | 🟡 Expected | Based on Ubuntu 24.04 |
| Debian 13 | 🟡 Expected | |
| Debian 12, Ubuntu 22.04 and older | ❌ | libadwaita older than 1.4 |
| Fedora, Arch and others | ❌ with the package | No `.deb` package; the files can be copied by hand |

Actual requirements: Python 3.10+, GTK 4.12+, libadwaita 1.4+, mbpfan, polkit, systemd.

## Desktop and the indicator

The app window works on any desktop. The top bar indicator needs AppIndicator support:

| Desktop | Indicator |
|---|---|
| Ubuntu (GNOME with the Ubuntu AppIndicators extension) | ✅ Tested, shown as two compact lines |
| Stock GNOME (Debian, Fedora) | 🟡 Needs the "AppIndicator and KStatusNotifierItem Support" extension |
| KDE Plasma, Cinnamon, XFCE, MATE | 🟡 Expected; may be shown at normal icon size instead of the compact readout |

## Graphics card in the indicator

The indicator shows the graphics card temperature from the first available source, in this order:

1. Apple's sensor for the discrete card (`TG0D`, then `TG0P`).
2. The card's Linux driver (`nouveau`, `nvidia`, `amdgpu`, `radeon`).
3. The Intel graphics inside the CPU (`TCGC`), for Macs without a discrete card.

If none is available a dash `–` is shown in place of the number.

## Add your result

If you try the app on a computer that is not in the "Tested" table, add a row with: the computer, its identifier,
the system, and what worked and what did not.
