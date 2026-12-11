"""
The two wheels of the Dropbot (DRV8833 motor driver).

    from motors import Motors

    motors = Motors()
    motors.drive(0.5, 0.5)    # left, right: -1 (full backward) .. 1 (full forward)
    motors.drive(-0.5, 0.5)   # turn on the spot, counterclockwise
    motors.stop()

Ported from Project-Emerge-dropbot-firmware:
https://github.com/Project-Emerge/Project-Emerge-dropbot-firmware/tree/main/src/drivers/motor_driver
"""
from machine import Pin, PWM

import board  # pylint: disable=unused-import  # keeps the board on

FREQUENCY = 20_000  # Hz, above hearing
MIN_DUTY = 0.3  # below this the motors do not start: any speed other than 0 is mapped onto MIN_DUTY..1


def duty(speed):
    """The duty cycle (0..65535) for the magnitude of ``speed``."""
    speed = min(abs(speed), 1)
    return 0 if speed == 0 else int((MIN_DUTY + speed * (1 - MIN_DUTY)) * 65535)


class Motors:
    def __init__(self):
        self.sleep = Pin(11, Pin.OUT, value=1)  # nSLEEP: high wakes the driver
        self.right = (PWM(Pin(10), freq=FREQUENCY, duty_u16=0), PWM(Pin(8), freq=FREQUENCY, duty_u16=0))  # AIN1, AIN2
        self.left = (PWM(Pin(0), freq=FREQUENCY, duty_u16=0), PWM(Pin(1), freq=FREQUENCY, duty_u16=0))  # BIN1, BIN2

    def drive(self, left, right):
        """Speed of each wheel, from -1 (backward) to 1 (forward)."""
        for (forward, backward), speed in ((self.left, left), (self.right, right)):
            forward.duty_u16(duty(speed) if speed > 0 else 0)
            backward.duty_u16(duty(speed) if speed < 0 else 0)

    def stop(self):
        self.drive(0, 0)


assert duty(0) == 0 and duty(1) == duty(-1) == 65535 and duty(0.01) > 0.3 * 65535
