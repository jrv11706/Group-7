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

# Define Encoder Pins
ENCR = 10 # Motor 1 (Right) Encoder
ENCL = 9  # Motor 2 (Left) Encoder

GPIO.setmode(GPIO.BCM)

##############State Controls#################
SW = [21, 20, 16, 12]
LED = [14, 15, 18, 23, 24]

for pin in SW:
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_DOWN)

for pin in LED:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

DONT_MOVE = 0
SINGLE = 1
MULTIPLE = 2
STRAIGHT = 3
FIGURE_8 = 4
SQUARE = 5
DEBUG = 6

FORWARD = 0
BACKWARD = 1
LEFT = 2
RIGHT = 3

state = DONT_MOVE 

##############################################

# Set up motor control pins as outputs
motor_pins = [M1F, M1S, M1B, M2F, M2S, M2B]
enc_pins = [ENCL, ENCR]

for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

for pin in enc_pins: # Encoder pins pulled down to avoid floating signals
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_DOWN)

# Set up PWM (Frequency = 1000Hz)
PWM_RIGHT = GPIO.PWM(M1S, 5)
PWM_LEFT = GPIO.PWM(M2S, 5)

# Turn off the motors
def power_off():
    PWM_RIGHT.stop()
    PWM_LEFT.stop()
    GPIO.output(M1F, GPIO.LOW)
    GPIO.output(M2F, GPIO.LOW)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2B, GPIO.LOW)

def move(duration:int, direction:int, dutyCycleR:int, dutyCycleL:int):

    power_off()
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

    PWM_RIGHT.start(dutyCycleR)
    PWM_LEFT.start(dutyCycleL)

    sleep(duration)
    power_off()

###############################################
    
# States functions
def SW3callback(channel):
    sleep(1)
    global state
    global SW
    if (GPIO.input(SW[3])):
        ###===Changing States===###
        switches = GPIO.input(SW[0]) + (GPIO.input(SW[1]) * 10) + (GPIO.input(SW[2]) * 100) + (GPIO.input(SW[3]) * 1000)
        if (switches == 1000):
            state = SINGLE
        elif (switches == 1001):
            state = MULTIPLE
        elif (switches == 1100):
            state = STRAIGHT
        elif (switches == 1101):
            state = FIGURE_8
        elif (switches == 1110):
            state = SQUARE
        elif (switches == 1111):
            state = DEBUG

        ###===States===###
        if (state == DONT_MOVE):
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            sleep(3)
            power_off()

            
        elif state == SINGLE:
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            sleep(3)

            
        elif state == MULTIPLE:
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            sleep(3)

            
        elif state == STRAIGHT:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            sleep(3)
            move(4, FORWARD, 40, 50)
            state = DONT_MOVE

            
        elif state == FIGURE_8:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            sleep(3)

            
        elif state == SQUARE:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.LOW)
            sleep(3)
            state = DONT_MOVE
            
        elif state == DEBUG:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.HIGH)
            sleep(3)

    else:
        state = DONT_MOVE

GPIO.add_event_detect(SW[3], GPIO.BOTH, callback=SW3callback, bouncetime=18)
    
###############################################
#### Main #### 
try:
    while(True):
        pass        

except KeyboardInterrupt:
    power_off()
    GPIO.cleanup()
