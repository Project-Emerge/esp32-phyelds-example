"""Show the IMU readings and the compass heading on the display and the serial console."""
import board  # first: keeps the board on and watches the power button
import time

from imu import IMU

imu = IMU()
while True:
    ax, ay, az = imu.acceleration()
    gx, gy, gz = imu.rotation()
    mx, my, mz = imu.magnetic()
    roll, pitch = imu.tilt()
    heading = imu.heading()
    print(f"acc {ax:.2f} {ay:.2f} {az:.2f}  rot {gx:.1f} {gy:.1f} {gz:.1f}  mag {mx:.1f} {my:.1f} {mz:.1f}  north {heading:.0f}")
    board.show(
        "IMU",
        f"a{ax:5.1f}{ay:5.1f}{az:5.1f}",
        f"g{gx:5.0f}{gy:5.0f}{gz:5.0f}",
        f"m{mx:5.0f}{my:5.0f}{mz:5.0f}",
        f"roll{roll:4.0f} pit{pitch:4.0f}",
        f"heading {heading:3.0f} deg",
    )
    time.sleep_ms(200)
