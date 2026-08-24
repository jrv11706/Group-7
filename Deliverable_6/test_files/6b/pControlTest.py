import RPi.GPIO as GPIO
from time import perf_counter
from time import sleep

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

# Define Encoder Pins
ENCR = 10 # Motor 1 (Right) Encoder
ENCL = 9  # Motor 2 (Left) Encoder

GPIO.setmode(GPIO.BCM)

# Set up motor control pins as outputs
motor_pins = [M1F, M1S, M1B, M2F, M2S, M2B]
enc_pins = [ENCL, ENCR]

for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

for pin in enc_pins: # Encoder pins pulled down to avoid floating signals
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_DOWN)

# Set up PWM (Frequency = 1000Hz)
PWM_RIGHT = GPIO.PWM(M1S, 25)
PWM_LEFT = GPIO.PWM(M2S, 25)

FORWARD = 0
BACKWARD = 1
LEFT = 2
RIGHT = 3

desiredRPM = 120
direction = FORWARD

if (direction == FORWARD):
    GPIO.output(M1F, GPIO.HIGH)
    GPIO.output(M2F, GPIO.HIGH)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2B, GPIO.LOW)
elif (direction == BACKWARD):
    GPIO.output(M1F, GPIO.LOW)
    GPIO.output(M2F, GPIO.LOW)
    GPIO.output(M1B, GPIO.HIGH)
    GPIO.output(M2B, GPIO.HIGH)
elif (direction == RIGHT):
    GPIO.output(M1F, GPIO.LOW)
    GPIO.output(M2F, GPIO.HIGH)
    GPIO.output(M1B, GPIO.HIGH)
    GPIO.output(M2B, GPIO.LOW)
elif (direction == LEFT):
    GPIO.output(M1F, GPIO.HIGH)
    GPIO.output(M2F, GPIO.LOW)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2B, GPIO.HIGH)
else:
    print("Invalid direction")

rDC = 65
lDC = 65

PWM_RIGHT.start(rDC)
r_start = perf_counter()
PWM_LEFT.start(lDC)
l_start = perf_counter()

def REncTrigger(channel):
    global r_start
    r_start = perf_counter()

def LEncTrigger(channel):
    global l_start
    l_start = perf_counter()

def CorrectR(endTime, startTime, targetRPM):
    delta = endTime - startTime
    secPerRev = delta * 20
    revPerSec = 1/secPerRev
    revPerMin = revPerSec * 60
    newDC = 0
    global rDC
    if (revPerMin > targetRPM):
        newDC = rDC * 0.9
    else:
        newDC = rDC * 1.1
    if (newDC > 100):
        newDC = 99

    if (newDC < 0):
        newDC = 15

    rDC = newDC
    PWM_RIGHT.ChangeDutyCycle(newDC)


def CorrectL(endTime, startTime, targetRPM):
    delta = endTime - startTime
    secPerRev = delta * 20
    revPerSec = 1/secPerRev
    revPerMin = revPerSec * 60
    newDC = 0
    global lDC
    if (revPerMin > targetRPM):
        newDC = lDC * 0.9
    else:
        newDC = lDC * 1.1

    if (newDC > 100):
        newDC = 99

    if (newDC < 0):
        newDC = 15

    lDC = newDC
    PWM_LEFT.ChangeDutyCycle(newDC)

GPIO.add_event_detect(ENCR, GPIO.RISING, callback=REncTrigger,bouncetime=25)
GPIO.add_event_detect(ENCL, GPIO.RISING, callback=LEncTrigger,bouncetime=25)

try:
    while True:
        CorrectR(perf_counter(), r_start, desiredRPM)
        CorrectL(perf_counter(), l_start, desiredRPM)
        print()
        print(rDC)
        print(lDC)
        sleep(1)
except:
    GPIO.cleanup()