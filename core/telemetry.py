"""Linux telemetry. Unavailable measurements are null, not fabricated."""
import datetime
import os
import platform
import shutil
import socket
import time
from pathlib import Path

def read(path):
    try:
        return Path(path).read_text().strip()
    except (OSError, UnicodeError):
        return None

def integer(path):
    try:
        return int(read(path))
    except (TypeError, ValueError):
        return None

def cpu_ticks(proc=Path("/proc")):
    try:
        fields = (read(proc / "stat") or "").splitlines()[0].split()
        if fields[0] != "cpu" or len(fields) < 5:
            return None
        ticks = [int(x) for x in fields[1:9]]
        return sum(ticks), ticks[3] + (ticks[4] if len(ticks) > 4 else 0)
    except (IndexError, ValueError):
        return None

def cpu_percent(old, new):
    if old is None or new is None:
        return None
    total, idle = new[0]-old[0], new[1]-old[1]
    if total <= 0 or not 0 <= idle <= total:
        return None
    return round(100*(total-idle)/total, 1)

def memory(proc=Path("/proc")):
    fields = {}
    for line in (read(proc / "meminfo") or "").splitlines():
        try:
            key, value = line.split(":", 1)
            fields[key] = int(value.split()[0])*1024
        except (ValueError, IndexError):
            continue
    def metric(total, free):
        if total is None or free is None or not 0 <= free <= total:
            return None
        return {"total_bytes": total, "used_bytes": total-free,
                "percent": round(100*(total-free)/total, 1) if total else None}
    return metric(fields.get("MemTotal"), fields.get("MemAvailable")), metric(fields.get("SwapTotal"), fields.get("SwapFree"))

def temperature(sys=Path("/sys")):
    values = []
    for p in (sys / "class/hwmon").glob("hwmon*"):
        if read(p / "name") not in {"coretemp", "k10temp", "cpu_thermal", "soc_thermal", "zenpower"}:
            continue
        for sensor in p.glob("temp*_input"):
            n = integer(sensor)
            if n is not None and -20 <= n/1000 <= 150:
                values.append(n/1000)
    if not values:
        for p in (sys / "class/thermal").glob("thermal_zone*"):
            if (read(p / "type") or "").lower() not in {"x86_pkg_temp", "cpu-thermal", "cpu_thermal", "soc_thermal", "soc-thermal"}:
                continue
            n = integer(p / "temp")
            if n is not None and -20 <= n/1000 <= 150:
                values.append(n/1000)
    return round(max(values), 1) if values else None

def power(sys=Path("/sys")):
    batteries, supplies = [], []
    for p in sorted((sys / "class/power_supply").glob("*")):
        kind = read(p / "type")
        if kind == "Battery":
            n = integer(p / "capacity")
            batteries.append({"name": p.name, "percent": n if n is not None and 0 <= n <= 100 else None, "status": read(p / "status")})
        elif kind in {"Mains", "USB", "USB_C"}:
            n = integer(p / "online")
            if n in (0,1):
                supplies.append(bool(n))
    return {"ac_online": any(supplies) if supplies else None, "batteries": batteries}

def network(sys=Path("/sys")):
    return [{"name": p.name, "state": read(p / "operstate"),
             "carrier": {0:False,1:True}.get(integer(p / "carrier"))}
            for p in sorted((sys / "class/net").glob("*")) if p.name != "lo"]

def snapshot(proc=Path("/proc"), sys=Path("/sys"), disk="/"):
    old = cpu_ticks(proc)
    time.sleep(0.15)
    cpu = cpu_percent(old, cpu_ticks(proc))
    ram, swap = memory(proc)
    try:
        d = shutil.disk_usage(disk)
        storage = {"total_bytes": d.total, "used_bytes": d.used, "free_bytes": d.free,
                   "percent": round(d.used/d.total*100, 1) if d.total else None}
    except OSError:
        storage = None
    try:
        uptime = float((read(proc / "uptime") or "").split()[0])
    except (ValueError, IndexError):
        uptime = None
    model = None
    for line in (read(proc / "cpuinfo") or "").splitlines():
        if line.startswith(("model name", "Hardware")) and ":" in line:
            model = line.split(":", 1)[1].strip()
            break
    os_name = platform.system()
    for line in (read("/etc/os-release") or "").splitlines():
        if line.startswith("PRETTY_NAME="):
            os_name = line.split("=",1)[1].strip('"')
            break
    return {"sampled_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "host": {"name": socket.gethostname(), "os": os_name, "kernel": platform.release(),
                     "architecture": platform.machine(), "cpu_model": model, "logical_cpus": os.cpu_count()},
            "cpu_percent": cpu, "memory": ram, "swap": swap, "storage": storage,
            "temperature_c": temperature(sys), "uptime_seconds": uptime,
            "network": network(sys), "power": power(sys)}
