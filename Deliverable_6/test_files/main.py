import RPi.GPIO as GPIO
import time
from motor import Motor
from car_controller import CarController
from mode_controller import ModeController

# Define GPIO Pins for Motors
left_motor = Motor(signal=13, forward=6, backward=19, encoder=23)
right_motor = Motor(signal=17, forward=22, backward=27, encoder=18)

# Create Car Controller
car = CarController(left_motor, right_motor)

# Define DIP Switch Pins
dip_pins = [17, 18, 27, 22]
mode_controller = ModeController(car, dip_pins)

try:
    print("Starting Car Control...")
    while True:
        mode_controller.execute_mode()
        time.sleep(1)  # Avoid rapid loop execution
except KeyboardInterrupt:
    print("Exiting program.")
    left_motor.cleanup()
    right_motor.cleanup()
    GPIO.cleanup()
