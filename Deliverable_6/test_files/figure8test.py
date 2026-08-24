import RPi.GPIO as GPIO
from time import sleep, time

# Disable warnings about already-used pins
GPIO.setwarnings(False)

# Set GPIO mode
GPIO.setmode(GPIO.BCM)

# Define motor pins
M1F = 6   # Motor 1 Forward (Right Wheel)
M1S = 13  # Motor 1 Speed (Enable - PWM)
M1B = 19  # Motor 1 Backward
M2F = 22  # Motor 2 Forward (Left Wheel)
M2S = 17  # Motor 2 Speed (Enable - PWM)
M2B = 27  # Motor 2 Backward

# Set up motor control pins as outputs
motor_pins = [M1F, M1S, M1B, M2F, M2S, M2B]
for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)

# Set up PWM (Frequency = 1000Hz)
PWM_RIGHT = GPIO.PWM(M1S, 1000)
PWM_LEFT = GPIO.PWM(M2S, 1000)
PWM_RIGHT.start(0)  # Start with 0% duty cycle
PWM_LEFT.start(0)

# Function to drive in a straight line
def move_straight(duration):
    PWM_RIGHT.ChangeDutyCycle(80)  # Both wheels move at the same speed
    PWM_LEFT.ChangeDutyCycle(80)
    GPIO.output([M1F, M2F], GPIO.HIGH)
    sleep(duration)
    PWM_RIGHT.ChangeDutyCycle(0)
    PWM_LEFT.ChangeDutyCycle(0)
    GPIO.output([M1F, M2F], GPIO.LOW)
# Function to drive in a left arc
def curve_left(duration):
    PWM_RIGHT.ChangeDutyCycle(80)  # Right wheel moves faster
    PWM_LEFT.ChangeDutyCycle(0)   # Left wheel moves slower
    GPIO.output([M1F, M2F], GPIO.HIGH)  # Both wheels move forward
    sleep(duration)
    PWM_RIGHT.ChangeDutyCycle(0)
    PWM_LEFT.ChangeDutyCycle(0)
    GPIO.output([M1F, M2F], GPIO.LOW)

# Function to drive in a right arc
def curve_right(duration):
    PWM_RIGHT.ChangeDutyCycle(0)  # Right wheel moves slower
    PWM_LEFT.ChangeDutyCycle(80)   # Left wheel moves faster
    GPIO.output([M1F, M2F], GPIO.HIGH)  # Both wheels move forward
    sleep(duration)
    PWM_RIGHT.ChangeDutyCycle(0)
    PWM_LEFT.ChangeDutyCycle(0)
    GPIO.output([M1F, M2F], GPIO.LOW)

# Move in a figure-8 pattern
for _ in range(1):  # Repeat for 3 cycles of figure-8
    move_straight(1.5)
    curve_left(1.5)  # Left arc
    move_straight(1.5)
    curve_right(1.5)  # Right arc
    move_straight(1.5)


# Cleanup GPIO
PWM_RIGHT.stop()
PWM_LEFT.stop()
GPIO.cleanup()
