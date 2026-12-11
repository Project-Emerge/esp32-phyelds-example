"""
A compass drawn on the display: the needle points to magnetic north, with the board flat.

Without calibrate_magnetometer.py the field of the board itself (motor magnets) is not removed,
and the needle can be off by tens of degrees.
"""
import board  # first: keeps the board on and watches the power button
import math
import time

from imu import IMU

UP = 0  # degrees from the x axis of the magnetometer to the top of the display: tune on the board
CX, CY, R = 32, 32, 30  # centre and radius of the dial

imu = IMU()
while True:
    heading = (imu.heading() + UP) % 360  # the top of the display is this many degrees clockwise from north
    north = math.radians(-heading)  # so north is this far counterclockwise from the top
    tip_x, tip_y = CX + int(R * 0.8 * math.sin(north)), CY - int(R * 0.8 * math.cos(north))
    tail_x, tail_y = CX - int(R * 0.4 * math.sin(north)), CY + int(R * 0.4 * math.cos(north))
    print(f"heading {heading:.0f}")
    oled = board.oled
    if oled is None:
        time.sleep_ms(200)
        continue
    oled.fill(0)
    oled.ellipse(CX, CY, R, R, 1)
    oled.line(tail_x, tail_y, tip_x, tip_y, 1)
    oled.fill_rect(tip_x - 1, tip_y - 1, 3, 3, 1)  # the north end of the needle
    oled.text("N", CX + int((R + 6) * math.sin(north)) - 3, CY - int((R + 6) * math.cos(north)) - 3, 1)
    oled.text("North", 72, 8, 1)
    oled.text(f"{heading:3.0f} deg", 72, 28, 1)
    oled.text("calib" if imu.magnetic_offset != (0, 0, 0) else "raw", 72, 48, 1)
    oled.show()
    time.sleep_ms(200)
