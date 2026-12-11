"""
Turn the robot towards magnetic north and drive there, steering with the magnetometer.

It turns its nose to north and drives forward, correcting the direction as it goes.
Run calibrate_magnetometer.py once on the robot first, or the heading can be far off.
Hold the power button for 3 s to stop it.

Debug: every step is printed on the serial console (uv run mpremote): Earth field, board field, heading, error, wheels.
"""
import board  # first: keeps the board on and watches the power button
import time

from imu import IMU
from motors import Motors

NOSE = 0  # degrees from the x axis of the magnetometer to the nose of the robot: tune on the robot
TURN_GAIN = 0.01  # turning speed per degree off north; negative if the robot turns away from north
FORWARD = 0.3  # driving speed once facing north
ALIGNED = 20  # degrees: closer than this to north, drive forward; farther, turn on the spot

imu = IMU()
motors = Motors()
try:
    ok = imu.magnetic_offset != (0, 0, 0)  # calibrate_magnetometer.py was run on this robot
    print("calibration", imu.magnetic_offset if ok else "none: run calibrate_magnetometer.py, the heading can be far off")
    while True:
        heading = (imu.heading() + NOSE) % 360
        error = (heading + 180) % 360 - 180  # -180..180: positive, north is to the left
        turn = max(-1, min(1, TURN_GAIN * error))
        forward = FORWARD if abs(error) < ALIGNED else 0
        motors.drive(forward - turn, forward + turn)
        x, y, z = imu.magnetic()
        print(f"mag {x:.1f} {y:.1f} {z:.1f} board {imu.magnetic_offset[0]:.1f} {imu.magnetic_offset[1]:.1f}"
              f" heading {heading:.0f} error {error:.0f} wheels {forward - turn:.2f} {forward + turn:.2f}")
        board.show("North", f"heading {heading:3.0f}", f"error {error:4.0f}", f"turn {turn:5.2f}",
                   f"mag {x:4.0f}{y:5.0f}", "calibrated" if ok else "not calibrated")
        time.sleep_ms(50)
finally:  # stop the wheels on any error or Ctrl-C
    motors.stop()
