"""Shared code for the Mac Fan Control for Linux app and its top bar indicator.

Everything here only reads from the system (no root needed): fans and temperatures from sysfs,
the current mode from the state file, and the user's language choice.
"""
import glob
import json
import os
import re

VERSION = "1.0.1"

SMC = "/sys/devices/platform/applesmc.768"
TESTING = os.environ.get("MACFAN_DRYRUN") == "1"          # development only: never touches the real fans
STATE = os.environ.get("MACFAN_STATE", "/etc/macfan-control.json") if TESTING else "/etc/macfan-control.json"
HELPER = os.environ.get("MACFAN_HELPER", "/usr/sbin/macfan-helper") if TESTING else "/usr/sbin/macfan-helper"
APP = "/usr/bin/macfan-control"

CONFIG_DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "mac-fan-control")
CONFIG = os.path.join(CONFIG_DIR, "config.json")

# ---------------------------------------------------------------------------
# Language
# ---------------------------------------------------------------------------
LANGUAGES = (("system", "System default"), ("en", "English"), ("ar", "العربية"))

AR = {
    "Mac Fan Control for Linux": "التحكم بمراوح الماك على لينكس",
    "Fans": "المراوح",
    "Control": "التحكم",
    "Temperature sensors": "حساسات الحرارة",
    "All fans": "كل المراوح",
    "Auto": "تلقائي",
    "Custom…": "مخصص…",
    "Min {min} · Max {max} RPM": "الأدنى {min} · الأقصى {max} دورة/د",
    "{rpm} RPM": "{rpm} دورة/د",
    "{t} °C": "{t} °م",
    "Auto: the Mac decides.  Custom: a constant speed, or a curve that follows the CPU temperature.":
        "تلقائي: الماك يقرر.  مخصص: سرعة ثابتة، أو منحنى يتبع حرارة المعالج.",
    "Fan control": "التحكم بالمراوح",
    "Cancel": "إلغاء",
    "OK": "موافق",
    "Constant RPM value": "سرعة ثابتة",
    "Sensor-based value (CPU temperature)": "حسب الحساس (حرارة المعالج)",
    "Safety: if the CPU reaches 90 °C the fans go to\nfull speed until it cools down.":
        "أمان: إذا وصل المعالج 90 °م تدور المراوح بأقصى\nسرعة حتى يبرد.",
    "Low temperature (°C)": "الحرارة المنخفضة (°م)",
    "Below this the fans stay at minimum speed": "تحتها تبقى المراوح على أدنى سرعة",
    "Medium temperature (°C)": "الحرارة المتوسطة (°م)",
    "Above this the fans start speeding up": "فوقها تبدأ المراوح بالتسارع",
    "High temperature (°C)": "الحرارة العالية (°م)",
    "At this the fans run at full speed": "عندها تدور المراوح بأقصى سرعة",
    "Automatic (controlled by the Mac)": "تلقائي (الماك يتحكم)",
    "Constant value of {rpm} RPM": "سرعة ثابتة {rpm} دورة/د",
    "Based on CPU temperature ({low} / {mid} / {high} °C)": "حسب حرارة المعالج ({low} / {mid} / {high} °م)",
    "Based on CPU temperature ({low}–{high} °C)": "حسب حرارة المعالج ({low}–{high} °م)",
    "No Mac fans found": "لم يتم العثور على مراوح ماك",
    "The Apple SMC driver (applesmc) is not loaded on this computer.":
        "تعريف Apple SMC (applesmc) غير محمّل على هذا الجهاز.",
    "Could not start the helper: {msg}": "تعذر تشغيل أداة التحكم: {msg}",
    "The change was not applied": "لم يتم تطبيق التغيير",
    "Language": "اللغة",
    "System default": "لغة النظام",
    "Main menu": "القائمة الرئيسية",
    # indicator
    "CPU: {t}": "المعالج: {t}",
    "GPU: {t}": "كرت الشاشة: {t}",
    "Fans: {list}": "المراوح: {list}",
    "Mode: {mode}": "الوضع: {mode}",
    "Open Mac Fan Control for Linux": "فتح التحكم بمراوح الماك",
    "Hide this indicator": "إخفاء هذا المؤشر",
    # fan names reported by the Mac
    "Left side": "الجهة اليسرى",
    "Right side": "الجهة اليمنى",
    "Exhaust": "العادم",
    "Master": "الرئيسية",
    "Main": "الرئيسية",
    "CPU": "المعالج",
    "HDD": "القرص الصلب",
    "ODD": "مشغل الأقراص",
    "PSU": "مزود الطاقة",
    "Fan {n}": "المروحة {n}",
    # sensors from the Linux drivers
    "CPU Package": "المعالج (الإجمالي)",
    "CPU Core {n}": "نواة المعالج {n}",
    "GPU (driver)": "كرت الشاشة (التعريف)",
}

# Apple SMC temperature keys -> (English, Arabic). Keys a Mac does not have are simply not shown.
SMC_NAMES = {
    "TC0P": ("CPU Proximity", "محيط المعالج"),
    "TC0D": ("CPU Diode", "دايود المعالج"),
    "TC0H": ("CPU Heatsink", "مبدد حرارة المعالج"),
    "TC0E": ("CPU Core (virtual 1)", "نواة المعالج (تقديري 1)"),
    "TC0F": ("CPU Core (virtual 2)", "نواة المعالج (تقديري 2)"),
    "TC1C": ("CPU Core 1 (SMC)", "نواة المعالج 1 (SMC)"),
    "TC2C": ("CPU Core 2 (SMC)", "نواة المعالج 2 (SMC)"),
    "TC3C": ("CPU Core 3 (SMC)", "نواة المعالج 3 (SMC)"),
    "TC4C": ("CPU Core 4 (SMC)", "نواة المعالج 4 (SMC)"),
    "TCGC": ("Intel GPU (in CPU)", "كرت Intel (داخل المعالج)"),
    "TCSA": ("CPU System Agent", "وحدة النظام في المعالج"),
    "TCXC": ("CPU PECI", "المعالج (PECI)"),
    "TG0D": ("GPU Diode", "دايود كرت الشاشة"),
    "TG0P": ("GPU Proximity", "محيط كرت الشاشة"),
    "TG0H": ("GPU Heatsink", "مبدد حرارة كرت الشاشة"),
    "TG1D": ("GPU Diode 2", "دايود كرت الشاشة 2"),
    "TG1F": ("GPU (filtered)", "كرت الشاشة (مفلتر)"),
    "TG1d": ("GPU Die", "شريحة كرت الشاشة"),
    "TA0P": ("Ambient", "حرارة المحيط"),
    "TM0P": ("Memory Proximity", "محيط الذاكرة"),
    "TM0S": ("Memory Slot", "منفذ الذاكرة"),
    "Tm0P": ("Mainboard Proximity", "محيط اللوحة الأم"),
    "TN0P": ("Northbridge Proximity", "محيط الجسر الشمالي"),
    "TP0P": ("Platform Controller Proximity", "محيط متحكم المنصة"),
    "TPCD": ("Platform Controller Die", "شريحة متحكم المنصة"),
    "Th1H": ("Left Heatpipe", "أنبوب التبريد الأيسر"),
    "Th2H": ("Right Heatpipe", "أنبوب التبريد الأيمن"),
    "Th0H": ("Heatpipe", "أنبوب التبريد"),
    "TH0P": ("Hard Drive Proximity", "محيط القرص الصلب"),
    "TO0P": ("Optical Drive Proximity", "محيط مشغل الأقراص"),
    "Tp0P": ("Power Supply Proximity", "محيط مزود الطاقة"),
    "TW0P": ("Wireless Module", "وحدة اللاسلكي"),
    "TL0P": ("Display Proximity", "محيط الشاشة"),
    "TI0P": ("Thunderbolt Proximity", "محيط Thunderbolt"),
    "Ts0P": ("Palm Rest", "مسند اليد"),
    "Ts0S": ("Memory Module Proximity", "محيط وحدة الذاكرة"),
    "Ts1S": ("Bottom Case (rear)", "الغطاء السفلي (الخلف)"),
    "Tsqf": ("Bottom Case (front)", "الغطاء السفلي (الأمام)"),
    "TB0T": ("Battery", "البطارية"),
    "TB1T": ("Battery Cell 1", "خلية البطارية 1"),
    "TB2T": ("Battery Cell 2", "خلية البطارية 2"),
    "TB3T": ("Battery Cell 3", "خلية البطارية 3"),
}

_language = None


def load_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            cfg = json.load(f)
            return cfg if isinstance(cfg, dict) else {}
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    tmp = CONFIG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f)
    os.replace(tmp, CONFIG)


def language_preference():
    """'system', 'en' or 'ar' as chosen in the app."""
    pref = load_config().get("language", "system")
    return pref if pref in ("system", "en", "ar") else "system"


def resolve_language(pref=None):
    pref = pref or language_preference()
    if pref in ("en", "ar"):
        return pref
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(var)
        if value:
            return "ar" if value.lower().startswith("ar") else "en"
    return "en"


def get_language():
    global _language
    if _language is None:
        _language = resolve_language()
    return _language


def set_language(pref):
    """Saves the choice ('system', 'en', 'ar') and switches the running program to it."""
    global _language
    cfg = load_config()
    cfg["language"] = pref
    save_config(cfg)
    _language = resolve_language(pref)


def reload_language():
    """Re-reads the saved choice (used by the indicator to follow a change made in the app)."""
    global _language
    new = resolve_language()
    changed = new != _language
    _language = new
    return changed


def is_rtl():
    return get_language() == "ar"


def _(text):
    return AR.get(text, text) if get_language() == "ar" else text


# ---------------------------------------------------------------------------
# Reading the Mac
# ---------------------------------------------------------------------------
def read_text(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return None


def read_int(path):
    try:
        return int(read_text(path))
    except (TypeError, ValueError):
        return None


def has_smc():
    return os.path.isdir(SMC)


def get_fans():
    """[{'n', 'label', 'rpm', 'min', 'max'}] for every fan the Mac reports."""
    out = []
    for p in sorted(glob.glob(SMC + "/fan*_input")):
        n = int(re.search(r"fan(\d+)_input$", p).group(1))
        base = f"{SMC}/fan{n}_"
        raw = (read_text(base + "label") or "").strip()
        out.append({
            "n": n,
            "label": _(raw) if raw else _("Fan {n}").format(n=n),
            "rpm": read_int(base + "input") or 0,
            "min": read_int(base + "min") or 0,
            "max": read_int(base + "max") or 1,
        })
    return out


def _hwmon(chips):
    """{chip: {label: degrees}} for the given Linux hwmon driver names."""
    out = {}
    for name_file in sorted(glob.glob("/sys/class/hwmon/hwmon*/name")):
        chip = read_text(name_file)
        if chip not in chips:
            continue
        base = name_file[:-4]
        for p in sorted(glob.glob(base + "temp*_input")):
            v = read_int(p)
            if v is None or v <= 0:
                continue
            label = read_text(p[:-6] + "_label") or os.path.basename(p)[:-6]
            out.setdefault(chip, {})[label] = v / 1000
    return out


GPU_DRIVERS = ("nouveau", "nvidia", "amdgpu", "radeon")


def smc_temps():
    """{SMC key: degrees} for all sensors the Mac reports with a plausible value."""
    out = {}
    for p in glob.glob(SMC + "/temp*_label"):
        key = read_text(p)
        v = read_int(p[:-6] + "_input")
        if key and v is not None and v > 0:
            out[key] = v / 1000
    return out


def cpu_temp():
    core = _hwmon(("coretemp",)).get("coretemp")
    if core:
        return core.get("Package id 0", max(core.values()))
    smc = smc_temps()
    for key in ("TC0D", "TC0P", "TC0H"):
        if key in smc:
            return smc[key]
    return None


def gpu_temp():
    smc = smc_temps()
    for key in ("TG0D", "TG0P", "TG0H"):
        if key in smc:
            return smc[key]
    drv = _hwmon(GPU_DRIVERS)
    for chip in GPU_DRIVERS:
        if chip in drv:
            return max(drv[chip].values())
    return smc.get("TCGC")          # Macs with only the Intel GPU inside the CPU


def get_temps():
    """[(localized name, degrees C)]: CPU first, then the Mac's own sensors, then GPU driver readings."""
    ar = get_language() == "ar"
    cpu = []
    for label, value in (_hwmon(("coretemp",)).get("coretemp") or {}).items():
        if label.startswith("Package"):
            cpu.append((0, _("CPU Package"), value))
        else:
            m = re.search(r"(\d+)$", label)
            cpu.append((1 + int(m.group(1)) if m else 99, _("CPU Core {n}").format(n=m.group(1) if m else label), value))
    cpu.sort()
    smc = [(SMC_NAMES[k][1 if ar else 0], v) for k, v in smc_temps().items() if k in SMC_NAMES]
    smc.sort(key=lambda s: s[0])
    drivers = _hwmon(GPU_DRIVERS)
    gpu = [(_("GPU (driver)"), max(vals.values())) for vals in drivers.values()]
    return [(name, value) for _order, name, value in cpu] + smc + gpu


# ---------------------------------------------------------------------------
# Fan mode
# ---------------------------------------------------------------------------
def get_state():
    try:
        with open(STATE) as f:
            s = json.load(f)
            return s if isinstance(s, dict) and "mode" in s else {"mode": "auto"}
    except (OSError, ValueError):
        return {"mode": "auto"}


def describe(state):
    if state.get("mode") == "fixed":
        return _("Constant value of {rpm} RPM").format(rpm=state.get("rpm", "?"))
    if state.get("mode") == "sensor":
        low, mid, high = state.get("low", "?"), state.get("mid"), state.get("max", "?")
        if mid:
            return _("Based on CPU temperature ({low} / {mid} / {high} °C)").format(low=low, mid=mid, high=high)
        return _("Based on CPU temperature ({low}–{high} °C)").format(low=low, high=high)
    return _("Automatic (controlled by the Mac)")


def degrees(t, unit=True):
    """'66 °C' / '66 °م', or a dash when the sensor is missing."""
    if t is None:
        return "–"
    return _("{t} °C").format(t=f"{t:.0f}") if unit else f"{t:.0f}°"
