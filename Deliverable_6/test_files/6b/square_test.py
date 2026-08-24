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

# Function to move forward with PWM
def move_forward(duration):
    start_time = time()
    target_duty_cycle = 90  # Default duty cycle (adjustable)
    
    PWM_RIGHT.ChangeDutyCycle(target_duty_cycle)
    PWM_LEFT.ChangeDutyCycle(target_duty_cycle)
    GPIO.output([M1F, M2F], GPIO.HIGH)  # Move both wheels forward
    
    sleep(duration)
    
    PWM_RIGHT.ChangeDutyCycle(0)
    PWM_LEFT.ChangeDutyCycle(0)
    GPIO.output([M1F, M2F], GPIO.LOW)

# Function to turn right (only right wheel moves)
def turn_right(duration):
    PWM_RIGHT.ChangeDutyCycle(90)  # Moderate speed
    GPIO.output(M1F, GPIO.HIGH)
    sleep(duration + 0.1)
    PWM_RIGHT.ChangeDutyCycle(0)
    GPIO.output(M1F, GPIO.LOW)

# Move in a square pattern
for _ in range(2):
    move_forward(1)  # Move forward
    sleep(0.5)
    turn_right(1)    # Turn right

# Cleanup GPIO
PWM_RIGHT.stop()
PWM_LEFT.stop()
GPIO.cleanup()
