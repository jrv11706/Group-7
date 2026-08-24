import RPi.GPIO as GPIO
from time import perf_counter
from time import sleep
import math

# # Deliverable 6 
# # Desgin Methodology
# # Group 7

# Define motor pins
M2F = 6   # Motor 2 Forward (Left Wheel)
M2S = 26  # Motor 2 Speed (Enable - PWM)
M2B = 19  # Motor 2 Backward
M1F = 22  # Motor 1 Forward (Right Wheel)
M1S = 17  # Motor 1 Speed (Enable - PWM)
M1B = 27  # Motor 1 Backward

GPIO.setmode(GPIO.BCM)

motor_pins = [M1F, M1S, M1B, M2F, M2S, M2B]

for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

PWM_RIGHT = GPIO.PWM(M1S, 5)
PWM_LEFT = GPIO.PWM(M2S, 5)

try:
    PWM_RIGHT.start(85)
    PWM_LEFT.start(85)
    GPIO.output(M1F, GPIO.HIGH)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2F, GPIO.HIGH)
    GPIO.output(M2B, GPIO.LOW)
    sleep(5)
    PWM_RIGHT.stop()
    PWM_LEFT.stop()
    sleep(0.5)

    GPIO.cleanup()
except:
    GPIO.cleanup()