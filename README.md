# ESP32 MicroPython examples

Examples for Dropbot boards with an ESP32-C6, 
and an SSD1306 display. 
The aggregate computing examples use [Phyelds](https://github.com/phyelds/phyelds) over ESP-NOW.

## Requirements

- A Dropbot board running MicroPython 1.29.0, connected over USB.
- Python 3.13 and [uv](https://docs.astral.sh/uv/).
- Two or more boards for the communication examples.

The pin assignments in `board.py` are specific to the Dropbot hardware.

## Flash MicroPython

The firmware binary is not stored in this repository. Download
[ESP32_GENERIC_C6-20260824-v1.29.0.bin](https://micropython.org/resources/firmware/ESP32_GENERIC_C6-20260824-v1.29.0.bin)
(other versions on [MicroPython downloads](https://micropython.org/download/ESP32_GENERIC_C6/)), connect the board and run once:

```sh
uv sync
uv run esptool --chip esp32c6 write-flash --erase-all 0 ESP32_GENERIC_C6-20260824-v1.29.0.bin
```

This command erases the entire flash. If the Dropbot powers off on reset,
hold its power button while flashing and deploying the first demo. Release
the button when the demo starts.

## Deploy

Install the host tools with `uv sync`, connect a board and run:

```sh
./deploy.sh                    # remember_demo.py
./deploy.sh scr_demo.py        # leader election and node count
./deploy.sh imu_demo.py        # accelerometer, gyroscope and magnetometer
./deploy.sh compass_demo.py    # compass needle on the display, heading on serial
./deploy.sh magnetometer_demo.py  # magnetometer only: raw, board field, Earth field, heading
./deploy.sh north_demo.py      # the robot turns to magnetic north and drives there
uv run mpremote run calibrate_magnetometer.py  # once per robot: turn it by hand, saves the motor magnets' field
```

The script builds the required Phyelds modules as MicroPython bytecode, 
installs the SSD1306 driver and copies the selected program as `main.py`. 
It replaces the existing `phyelds` directory and `main.py` on the board, 
then resets it. 
Use the same Phyelds version on all communicating boards. 
The script pins Phyelds 10.0.0 and `mpy-cross` 1.29.0.post2; 
match the compiler version to the firmware when changing MicroPython versions.

Connect to the serial REPL with `uv run mpremote`. 
The aggregate examples communicate over ESP-NOW and report results on the display and serial console.

## Files

- `board.py`: power button, display and ESP-NOW host.
- `remember_demo.py`: round counter and neighbors.
- `scr_demo.py`: leader election, hop distance and node count.
- `imu.py`: the nine-axis IMU (BMI270 + MMC5983MA): `IMU().acceleration()`, `rotation()`, `magnetic()`, `tilt()`, `temperature()`.
- `imu_demo.py`: IMU readings on the display.
- `compass_demo.py`: compass dial and magnetic heading with the robot held flat.
- `magnetometer_demo.py`: all the magnetometer data on the display.
- `motors.py`: the two wheels (DRV8833): `Motors().drive(left, right)`, `stop()`.
- `north_demo.py`: drive towards magnetic north with the magnetometer.
- `calibrate_magnetometer.py`: measure once the field of the robot itself, so the heading is right from the start.
- `bmi270_config.bin`: configuration image the BMI270 needs at every start, from Bosch's [BMI270 SensorAPI](https://github.com/boschsensortec/BMI270_SensorAPI) (BSD-3-Clause).
- `deploy.sh`: build and copy a selected example to the board.

Generated files, virtual environments and downloaded firmware are ignored by Git.
