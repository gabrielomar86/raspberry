# raspberry

Car alarm built on a Raspberry Pi: door sensors, a sound sensor, a siren, a camera, Bluetooth control and email alerts.

| Path | Purpose |
|---|---|
| `pybluez/` | Copy of the third-party [PyBluez](https://github.com/karulis/pybluez) Bluetooth library (see its `COPYING` file). My alarm is in `examples/simple/alarma.py`. |
| `respaldosimple/` | Backup of a shorter version of the alarm, a sensor test (`pin4.py`) and PyBluez sample scripts. |
| `respaldoSO/` | Backup of the Pi's boot partition settings. Firmware binaries are not included. |
| `nuevo/` | Boot partition settings from another SD card copy. Firmware binaries are not included. |
| `inicializador.sh` | Startup script that enables Bluetooth and launches the alarm. |
| `resolucamara.py` | Camera resolution test. |

**Technology:** Python 2, RPi.GPIO, gpiozero, picamera, PyBluez.

**Status:** archived. It needs the original hardware. Replace the `CHANGE_ME` values to use the email alerts.
