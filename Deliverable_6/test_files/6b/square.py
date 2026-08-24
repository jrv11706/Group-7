import RPi.GPIO as GPIO
from time import sleep, perf_counter

# Define motor pins
M2F = 6   # Motor 2 Forward (Left Wheel)
M2S = 13  # Motor 2 Speed (Enable - PWM)
M2B = 19  # Motor 2 Backward
M1F = 22  # Motor 1 Forward (Right Wheel)
M1S = 17  # Motor 1 Speed (Enable - PWM)
M1B = 27  # Motor 1 Backward

# Define Encoder Pins
ENCR = 18 # Motor 1 (Right) Encoder
ENCL = 23 # Motor 2 (Left) Encoder

GPIO.setmode(GPIO.BCM)

# Set up motor control pins as outputs
motor_pins = [M1F, M1S, M1B, M2F, M2S, M2B]
enc_pins = [ENCL, ENCR]
for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)
for pin in enc_pins:
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_OFF)

# Set up PWM (Frequency = 1000Hz)
PWM_RIGHT = GPIO.PWM(M1S, 1000)  # Right motor speed control
PWM_LEFT = GPIO.PWM(M2S, 1000)   # Left motor speed control

PWM_RIGHT.start(0)
PWM_LEFT.start(0)

# Initial duty cycles
dcR = 70  # Right wheel speed
dcL = 70  # Left wheel speed

# Encoder tracking variables
currENCR = GPIO.input(ENCR)
prevENCR = 0
timeRstart = 0
timeRend = 0
timeRdelt = 0

currENCL = GPIO.input(ENCL)
prevENCL = 0
timeLstart = 0
timeLend = 0
timeLdelt = 0

def move_forward(duration=1.5):
    """Move forward with encoder-based speed correction"""
    global dcR, dcL

    GPIO.output(M1F, GPIO.HIGH)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2F, GPIO.HIGH)
    GPIO.output(M2B, GPIO.LOW)

    PWM_RIGHT.ChangeDutyCycle(dcR)
    PWM_LEFT.ChangeDutyCycle(dcL)

    start_time = perf_counter()
    while (perf_counter() - start_time) < duration:
        sleep(0.000075)

        # Right Encoder Check
        global currENCR, prevENCR, timeRstart, timeRend, timeRdelt
        prevENCR = currENCR
        currENCR = GPIO.input(ENCR)
        if ((currENCR == 1) and (prevENCR == 0)):
            timeRstart = timeRend
            timeRend = perf_counter()
            timeRdelt = timeRend - timeRstart

        # Left Encoder Check
        global currENCL, prevENCL, timeLstart, timeLend, timeLdelt
        prevENCL = currENCL
        currENCL = GPIO.input(ENCL)
        if ((currENCL == 1) and (prevENCL == 0)):
            timeLstart = timeLend
            timeLend = perf_counter()
            timeLdelt = timeLend - timeLstart

            # Adjust left motor speed based on encoder differences
            if (timeRdelt < timeLdelt):  # Right side is moving faster
                dcL += 1
                if dcL > 100:
                    dcL = 100
                PWM_LEFT.ChangeDutyCycle(dcL)

            if (timeRdelt > timeLdelt):  # Left side is moving faster
                dcL -= 1
                if dcL < 0:
                    dcL = 0
                PWM_LEFT.ChangeDutyCycle(dcL)

    # Stop motors
    PWM_RIGHT.ChangeDutyCycle(0)
    PWM_LEFT.ChangeDutyCycle(0)
    sleep(0.5)

def turn_90_degrees(duration=0.8, speed=70):
    """Turn 90 degrees to the right"""
    GPIO.output(M1F, GPIO.LOW)  # Right wheel stops
    GPIO.output(M1B, GPIO.LOW)

    GPIO.output(M2F, GPIO.HIGH)  # Left wheel moves forward
    GPIO.output(M2B, GPIO.LOW)

    PWM_RIGHT.ChangeDutyCycle(0)  # Right motor does not move
    PWM_LEFT.ChangeDutyCycle(speed)

    sleep(duration)

    # Stop motors
    PWM_RIGHT.ChangeDutyCycle(0)
    PWM_LEFT.ChangeDutyCycle(0)
    sleep(0.5)

try:
    for _ in range(4):  # Repeat 4 times for a square
        move_forward(duration=1.2)  # Move forward with speed correction
        sleep(0.5) 
        turn_90_degrees(duration=0.8, speed=70)  # Turn right

    GPIO.cleanup()
except KeyboardInterrupt:
    GPIO.cleanup()
