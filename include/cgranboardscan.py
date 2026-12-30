import subprocess
import re
import threading
import time


def plain(text):
    '''
    What bluetoothctl writes without its colours (BlueZ 5.82 writes them in a pipe too : a device in grey
    was not recognized)
    '''
    return re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]|[\x01\x02]", "", text)


def power_on():
    '''
    The Bluetooth of the Raspberry turned on. Turned off on the desktop, it is blocked by the system (rfkill, kept
    at the next starts) : « power on » alone failed (org.bluez.Error.Failed). True : on
    '''
    try:
        subprocess.run(
            ["sudo", "-n", "rfkill", "unblock", "bluetooth"],
            capture_output=True, timeout=5, check=False
        )
    except (OSError, subprocess.SubprocessError):
        pass
    # (just unblocked, it answers after a moment)
    for attempt in range(4):
        if attempt:
            time.sleep(0.5)
        try:
            if subprocess.run(
                    ["bluetoothctl", "power", "on"],
                    capture_output=True, timeout=5, check=False
            ).returncode == 0:
                return True
        except (OSError, subprocess.SubprocessError):
            pass
    return False


def scan(duration=10, cancel=None):
    '''
    The Bluetooth devices with a name seen around for so many seconds : [{'address', 'name'}] ; cancel : called
    while it searches, True stops it (Échap, Retour : None returned at once)
    '''
    if not power_on():
        raise RuntimeError("Bluetooth not turned on")

    process = subprocess.Popen(
        ["bluetoothctl", "--timeout", str(duration),
         "scan", "le"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True
    )
    # (its output read meanwhile : a full pipe would block it)
    lines = []
    reader = threading.Thread(target=lambda: lines.extend(process.stdout), daemon=True)
    reader.start()
    end = time.monotonic() + duration + 5
    while process.poll() is None:
        if cancel is not None and cancel():
            process.kill()
            process.wait()
            return None
        if time.monotonic() > end:
            process.kill()
            break
        if cancel is None:
            time.sleep(0.1)
    process.wait()
    reader.join(2)

    output = plain("".join(lines))

    visible = set()

    for line in output.splitlines():
        if "[NEW]" in line or "RSSI:" in line:
            match = re.search(
                r"Device\s+([0-9A-Fa-f:]{17})",
                line
            )
            if match:
                visible.add(match.group(1).upper())

    result = subprocess.run(
        ["bluetoothctl", "devices"],
        capture_output=True,
        text=True,
        timeout=5,
        check=True
    )

    devices = {}

    for line in plain(result.stdout).splitlines():
        match = re.match(
            r"Device\s+([0-9A-Fa-f:]{17})\s+(.+)",
            line.strip()
        )

        if match:
            address, name = match.groups()
            address = address.upper()

            # (no name said : its address again, with dashes)
            if name.upper().replace("-", ":") != address and address in visible:
                devices[address] = name

    return [
        {"address": address, "name": name}
        for address, name in devices.items()
    ]
