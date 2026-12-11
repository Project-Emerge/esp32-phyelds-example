"""
Measure the field of the board itself (motor magnets) once, and save it for imu.py.

Run it from the computer, it does not replace main.py:  uv run mpremote run calibrate_magnetometer.py
Then turn the robot by hand, flat on the floor, slowly, until the display says saved (a full turn).
The field is fixed to the board: redo it only if magnets, motors or the board change.
"""
import board  # first: keeps the board on and watches the power button
import os
import time

import imu

SPAN = 40  # uT on x and y: a full turn sweeps about twice the horizontal Earth field, ~46 uT in Italy

try:
    os.remove(imu.OFFSET_FILE)  # learn from scratch, not on top of an old calibration
except OSError:
    pass
sensor = imu.IMU()  # no saved file: raw readings
low = high = sensor.magnetic()
while True:
    raw = sensor.magnetic()
    low, high = tuple(map(min, low, raw)), tuple(map(max, high, raw))
    span_x, span_y = high[0] - low[0], high[1] - low[1]
    board.show("Calibration", "turn me flat", "slowly, a full", "turn", f"x {span_x:3.0f}/{SPAN} uT", f"y {span_y:3.0f}/{SPAN} uT")
    if min(span_x, span_y) >= SPAN:
        break
    time.sleep_ms(20)
x, y = (low[0] + high[0]) / 2, (low[1] + high[1]) / 2  # centre of the circle the Earth's field draws
with open(imu.OFFSET_FILE, "w") as saved:
    saved.write(f"{x} {y}")
radius = (span_x + span_y) / 4
print(f"saved {imu.OFFSET_FILE}: board field {x:.1f} {y:.1f} uT; horizontal Earth field {radius:.1f} uT (Italy ~23)")
board.show("Calibration", "saved", f"board {x:.0f} {y:.0f} uT", f"earth {radius:.0f} uT")
