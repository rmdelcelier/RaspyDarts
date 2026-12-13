import subprocess
import re
import time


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


def scan(duration=10):
    if not power_on():
        raise RuntimeError("Bluetooth not turned on")

    result = subprocess.run(
        ["bluetoothctl", "--timeout", str(duration),
         "scan", "le"],
        capture_output=True,
        text=True,
        timeout=duration + 5
    )

    output = re.sub(
        r"\x1b\[[0-?]*[ -/]*[@-~]",
        "", result.stdout
    )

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

    for line in result.stdout.splitlines():
        match = re.match(
            r"Device\s+([0-9A-Fa-f:]{17})\s+(.+)",
            line.strip()
        )

        if match:
            address, name = match.groups()
            address = address.upper()

            if ("GRANBOARD" in name.upper()
                    and address in visible):
                devices[address] = name

    return [
        {"address": address, "name": name}
        for address, name in devices.items()
    ]
