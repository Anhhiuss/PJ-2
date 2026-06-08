from hardware.servo_pca9685 import ServoControllerPCA9685, ServoKitConfig
import time

print("Creating servo...")

servo = ServoControllerPCA9685(
    ServoKitConfig(
        pan_channel=0,
        tilt_channel=1
    )
)

print("90")
servo.set_angle(pan=90, tilt=90)
time.sleep(2)

print("120")
servo.set_angle(pan=120, tilt=90)
time.sleep(2)

print("60")
servo.set_angle(pan=60, tilt=90)

print("Done")