import cv2
import time

from hardware.servo_pca9685 import (
    ServoControllerPCA9685,
    ServoKitConfig
)

from hardware.laser_control import LaserController

# ------------------
# Hardware
# ------------------

servo = ServoControllerPCA9685(
    ServoKitConfig()
)

laser = LaserController()

servo.set_angle(
    pan=90,
    tilt=90
)

# ------------------
# Camera
# ------------------

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open camera")
    raise SystemExit

print("FULL GREEN TEST STARTED")

last_fire = 0

while True:

    ret, frame = cap.read()

    if not ret:
        continue

    h, w = frame.shape[:2]

    hsv = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2HSV
    )

    lower_green = (40, 80, 40)
    upper_green = (85, 255, 255)

    mask = cv2.inRange(
        hsv,
        lower_green,
        upper_green
    )

    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,
        (5, 5)
    )

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        kernel
    )

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_CLOSE,
        kernel
    )

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    if not contours:
        continue

    c = max(
        contours,
        key=cv2.contourArea
    )

    area = cv2.contourArea(c)

    if area < 3000:
        continue

    x, y, bw, bh = cv2.boundingRect(c)

    cx = x + bw / 2
    cy = y + bh / 2

    err_x = (cx - w / 2) / (w / 2)
    err_y = (cy - h / 2) / (h / 2)

    pan = max(
        20,
        min(
            160,
            90 - err_x * 70
        )
    )

    tilt = max(
        20,
        min(
            160,
            90 + err_y * 70
        )
    )

    servo.set_angle(
        pan=pan,
        tilt=tilt
    )

    print(
        f"GREEN area={area:.0f} "
        f"center=({cx:.0f},{cy:.0f}) "
        f"pan={pan:.1f} "
        f"tilt={tilt:.1f}"
    )

    # Nếu gần tâm ảnh thì bắn
    centered = (
        abs(err_x) < 0.15 and
        abs(err_y) < 0.15
    )

    if centered:

        now = time.time()

        if now - last_fire > 2.0:

            print("LASER FIRE")

            try:
                for _ in range(5):
                    laser.on()
                    time.sleep(0.05)

                    laser.off()
                    time.sleep(0.05)

            finally:
                laser.off()

            last_fire = now

    time.sleep(0.05)