"""Show everything the magnetometer gives, in microtesla, on the display and the serial console."""
import board  # first: keeps the board on and watches the power button
import math
import time

from imu import IMU

imu = IMU()
while True:
    x, y, z = imu.magnetic()  # raw minus the board's own field, learnt while the board turns
    ox, oy, oz = imu.magnetic_offset  # field of the board itself (motor magnets), z not learnt
    strength = math.sqrt(x * x + y * y)  # horizontal Earth field, about 23 uT in Italy: far from it, turn the board
    heading = imu.heading()
    print(f"raw {x + ox:.1f} {y + oy:.1f} {z + oz:.1f}  board {ox:.1f} {oy:.1f} {oz:.1f}"
          f"  earth {x:.1f} {y:.1f} {z:.1f}  horizontal {strength:.1f}  heading {heading:.0f}")
    board.show(
        "Magnetometer uT",
        f"r{x + ox:5.0f}{y + oy:5.0f}{z + oz:5.0f}",
        f"b{ox:5.0f}{oy:5.0f}{oz:5.0f}",
        f"e{x:5.0f}{y:5.0f}{z:5.0f}",
        f"horiz {strength:.1f} uT",
        f"heading {heading:3.0f} deg",
    )
    time.sleep_ms(200)
