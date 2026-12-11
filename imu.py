"""
The nine-axis IMU of the Dropbot: accelerometer, gyroscope and magnetometer.

    from imu import IMU

    imu = IMU()
    ax, ay, az = imu.acceleration()  # m/s^2, about (0, 0, 9.8) with the board flat
    gx, gy, gz = imu.rotation()      # deg/s, about (0, 0, 0) with the board still
    mx, my, mz = imu.magnetic()      # microtesla, the Earth's field is 25-65 uT
    roll, pitch = imu.tilt()         # degrees, (0, 0) with the board flat
    imu.heading()                    # degrees from magnetic north, 0-360, board flat
    imu.temperature()                # degrees Celsius, of the chip

Two chips on the I2C bus of the display: a Bosch BMI270 (accelerometer, gyroscope) and a
MEMSIC MMC5983MA (magnetometer). Readings are raw, in the axes of the chips: no bias removal,
the magnetometer removes the field of the board itself (motor magnets) if calibrate_magnetometer.py
has saved it in OFFSET_FILE: without it the heading can be off by tens of degrees.
Ported from the Rust drivers of Project-Emerge-dropbot-firmware:
https://github.com/Project-Emerge/Project-Emerge-dropbot-firmware/tree/main/src/drivers/imu
"""
import math
import struct
import time

import board

BMI270_ADDRESSES = (0x68, 0x69)  # SDO low or high: the first that answers
MMC5983MA = 0x30
CONFIG_FILE = "bmi270_config.bin"  # Bosch configuration image: the BMI270 does not start without it
OFFSET_FILE = "magnetic_offset.txt"  # field of the board itself, "x y" in uT, written by calibrate_magnetometer.py
CHUNK = 128  # bytes of the image per I2C write

GRAVITY = 9.80665
ACCEL_SCALE = 4 * GRAVITY / 32768  # m/s^2 per count, at +-4 g
GYRO_SCALE = 1000 / 32768  # deg/s per count, at +-1000 deg/s
HEADING_DIRECTION = 1  # set to -1 if heading() goes down when the board turns clockwise (seen from above)


def field(data):
    """Microtesla from the 7 output bytes of the MMC5983MA: 18 bits per axis, 0 field = 131072."""
    return tuple(
        ((data[i] << 10 | data[i + 1] << 2 | data[6] >> (6 - i) & 3) - 131072) / 163.84
        for i in (0, 2, 4)
    )


class IMU:
    """Start both chips (about 0.3 s, the BMI270 needs its configuration uploaded at every start)."""

    def __init__(self, i2c=board.i2c):
        if i2c is None:
            raise OSError("IMU I2C bus unavailable")
        self.i2c = i2c
        self.bmi270 = self._start_bmi270()
        self._start_mmc5983ma()
        self.magnetic_offset = (0, 0, 0)  # field of the board itself, subtracted from every reading
        try:
            with open(OFFSET_FILE) as saved:
                x, y = (float(v) for v in saved.read().split())
            self.magnetic_offset = (x, y, 0)
        except (OSError, ValueError):  # not calibrated: raw readings
            pass

    def acceleration(self):
        """(x, y, z) in m/s^2, gravity included."""
        return tuple(v * ACCEL_SCALE for v in struct.unpack("<3h", self._read(self.bmi270, 0x0C, 6)))

    def rotation(self):
        """(x, y, z) angular speed in degrees per second."""
        return tuple(v * GYRO_SCALE for v in struct.unpack("<3h", self._read(self.bmi270, 0x12, 6)))

    def magnetic(self):
        """(x, y, z) magnetic field in microtesla, minus the field of the board itself if calibrated."""
        return tuple(v - o for v, o in zip(field(self._read(MMC5983MA, 0x00, 7)), self.magnetic_offset))

    def heading(self):
        """Degrees from magnetic north to the x axis of the chip, 0-360, clockwise. Board flat."""
        x, y, _ = self.magnetic()
        return HEADING_DIRECTION * math.degrees(math.atan2(y, x)) % 360

    def tilt(self):
        """(roll, pitch) in degrees from gravity: right only while the board is not accelerating."""
        x, y, z = self.acceleration()
        return math.degrees(math.atan2(y, z)), math.degrees(math.atan2(-x, math.sqrt(y * y + z * z)))

    def temperature(self):
        """Temperature of the BMI270 in degrees Celsius, None in the first milliseconds."""
        raw = struct.unpack("<h", self._read(self.bmi270, 0x22, 2))[0]
        return None if raw == -32768 else raw / 512 + 23

    def _read(self, address, register, size):
        return self.i2c.readfrom_mem(address, register, size)

    def _write(self, address, register, value):
        self.i2c.writeto_mem(address, register, bytes([value]))

    def _start_bmi270(self):
        """Reset, upload the configuration, then 200 Hz, +-4 g, +-1000 deg/s. Its address."""
        for address in BMI270_ADDRESSES:
            try:
                if self._read(address, 0x00, 1)[0] == 0x24:  # CHIP_ID
                    break
            except OSError:  # nothing on this address
                pass
        else:
            raise OSError("BMI270 not found")
        self._write(address, 0x7E, 0xB6)  # CMD: soft reset
        time.sleep_ms(5)
        self._write(address, 0x7C, 0x00)  # PWR_CONF: power save off, or the upload does not land
        time.sleep_ms(1)
        self._write(address, 0x59, 0x00)  # INIT_CTRL: upload in progress
        with open(CONFIG_FILE, "rb") as image:
            offset = 0
            while True:
                chunk = image.read(CHUNK)
                if not chunk:
                    break
                word = offset // 2  # INIT_ADDR counts 16-bit words: bits 3:0 and 11:4
                self._write(address, 0x5B, word & 0x0F)
                self._write(address, 0x5C, (word >> 4) & 0xFF)
                self.i2c.writeto_mem(address, 0x5E, chunk)  # INIT_DATA
                offset += len(chunk)
        self._write(address, 0x59, 0x01)  # INIT_CTRL: upload done
        time.sleep_ms(150)
        status = self._read(address, 0x21, 1)[0]  # INTERNAL_STATUS
        if status & 0x0F != 0x01:
            raise OSError(f"BMI270 configuration failed, status {status:#x}")
        self._write(address, 0x7D, 0x0E)  # PWR_CTRL: accelerometer, gyroscope, temperature
        self._write(address, 0x40, 0x89)  # ACC_CONF: 200 Hz
        self._write(address, 0x41, 0x01)  # ACC_RANGE: +-4 g
        self._write(address, 0x42, 0xC9)  # GYR_CONF: 200 Hz, low noise
        self._write(address, 0x43, 0x01)  # GYR_RANGE: +-1000 deg/s
        self._write(address, 0x7C, 0x02)  # PWR_CONF: power save off
        time.sleep_ms(50)  # the gyroscope spins up in ~45 ms
        return address

    def _start_mmc5983ma(self):
        """Reset, then measure continuously at 100 Hz with automatic set/reset (cancels its offset)."""
        product = self._read(MMC5983MA, 0x2F, 1)[0]
        if product != 0x30:
            raise OSError(f"MMC5983MA not found, product id {product:#x}")
        self._write(MMC5983MA, 0x0A, 0x80)  # CONTROL_1: soft reset
        time.sleep_ms(15)
        self._write(MMC5983MA, 0x0A, 0x00)  # CONTROL_1: 100 Hz bandwidth
        self._write(MMC5983MA, 0x09, 0x20)  # CONTROL_0: automatic set/reset
        self._write(MMC5983MA, 0x0B, 0xCD)  # CONTROL_2: continuous at 100 Hz
        time.sleep_ms(20)


assert field(bytes([0x80, 0, 0x80, 0, 0x80, 0, 0])) == (0, 0, 0)  # zero field
assert field(bytes([0x90, 0, 0x80, 0, 0x7F, 0xFF, 0x0C])) == (100, 0, -1 / 163.84)  # 1 gauss, 0, -1 count
