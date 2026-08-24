# # Deliverable 6 
# # this script describes the movement of the raspberry pi in different configurations 
# # Desgin Methodology
# # Edwin - Group 7
# updated version 10FEB2025

import RPi.GPIO as GPIO
from time import perf_counter
from time import sleep
import math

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

# Geometric Parameters 
disk_slots = 20 # each enconder contains 20 slits
wheeldiameter = 68 # diameter in millimeters 

# Add counters for each wheel- used to catch values when being read from sensor
counter1 = 0
counter2 = 0

##############State Controls#################
SW = [12, 16, 20, 21]
LED = [25, 15, 5, 4, 14]

DONT_MOVE = 0
SINGLE = 1
MULTIPLE = 2
STRAIGHT = 3
FIGURE_8 = 4
SQUARE = 5
DEBUG = 6

state = DONT_MOVE 

for pin in SW:
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_DOWN)

for pin in LED:
    GPIO.setup(pin, GPIO.OUT)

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
PWM_RIGHT = GPIO.PWM(M1S, 25)
PWM_LEFT = GPIO.PWM(M2S, 25)

################### Event Detection ##################
# Interrupt Callback Functions 

def motor1_pulse(channel): 
    global counter1
    counter1 += 1
    #rotation1 = (counter1 / disk_slots) * 60 # Calculates RPM form Motor1
    #print("M1 Count: "+ counter1 + ", "+ rotation1 + " RPM ")

def motor2_pulse(channel): 
    global counter2
    counter2 += 1
    #rotation2 = (counter2 / disk_slots) * 60 # Calculates RPM form Motor1
    #print("M2 Count: "+ counter2 + ", "+ rotation2 + " RPM ")

GPIO.add_event_detect(ENCR, GPIO.RISING, callback=motor1_pulse, bouncetime=25)
GPIO.add_event_detect(ENCL, GPIO.RISING, callback=motor2_pulse, bouncetime=25)

################## Define Functions #############################################
# Function to convert from centimeters to steps 
# Reset counter
def counter_reset(): 
    counter1 = 0; 
    counter2 = 0; 

# Give number of centimeters you want the car to travel
def convert_cm_to_steps(cm): 
    result = 0
    circumference = (( wheeldiameter * math.pi ) / 10) # calc the circumference
    cm_step = circumference / disk_slots
    result = round(cm / cm_step)
    return result # Returns the number of steps

# Turn off the motors
def power_off():
    PWM_RIGHT.stop()
    PWM_LEFT.stop()
    GPIO.output(M1F, GPIO.LOW)
    GPIO.output(M2F, GPIO.LOW)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2B, GPIO.LOW)

#########################################
# Function to move wheels forward 
def move_forward(steps, mspeed): 

    # reset counters to zero 
    counter_reset()

    # Begin the PWM Signal, setting speed
    PWM_RIGHT.start(mspeed)
    PWM_LEFT.start(mspeed)
    sleep(0.5)

    # Start wheels - Moves FORWARD 
    GPIO.output(M1F, GPIO.HIGH)
    GPIO.output(M2F, GPIO.HIGH)

    # Count steps and continue until completed steps
    while (steps > counter1 and steps > counter2):
        if (steps > counter1):
            GPIO.output(M1F, GPIO.HIGH)
            GPIO.output(M2F, GPIO.HIGH)
        else:
            GPIO.output(M1F, GPIO.LOW)
            GPIO.output(M2F, GPIO.LOW)
        if (steps > counter2):
            GPIO.output(M1F, GPIO.HIGH)
            GPIO.output(M2F, GPIO.HIGH)
        else:
            GPIO.output(M1F, GPIO.LOW)
            GPIO.output(M2F, GPIO.LOW)

    # Turn off PWM 
    sleep(0.5)
    power_off()

    # reset counters to zero 
    counter_reset()

#############################################
def reverse_dir(steps, mspeed): 
    # reset counters to zero 
    counter_reset()

    # Begin the PWM Signal, setting speed
    PWM_RIGHT.start(mspeed)
    PWM_LEFT.start(mspeed)
    sleep(0.5)

    # Start wheels - Moves REVERSE 
    GPIO.output(M1B, GPIO.HIGH)
    GPIO.output(M2B, GPIO.HIGH)

    # Count steps and continue until completed steps
    while (steps > counter1 and steps > counter2):
        if (steps > counter1):
            GPIO.output(M1B, GPIO.HIGH)
            GPIO.output(M2B, GPIO.HIGH)
        else:
            GPIO.output(M1B, GPIO.LOW)
            GPIO.output(M2B, GPIO.LOW)
        if (steps > counter2):
            GPIO.output(M1B, GPIO.HIGH)
            GPIO.output(M2B, GPIO.HIGH)
        else:
            GPIO.output(M1B, GPIO.LOW)
            GPIO.output(M2B, GPIO.LOW)
    
    # Turn off PWM 
    sleep(0.5)
    power_off()

    # reset counters to zero 
    counter_reset()

########################################
def left_turn(steps, mspeed): 
    # reset counters to zero 
    counter_reset()

    # Begin the PWM Signal
    PWM_RIGHT.start(mspeed)
    PWM_LEFT.start(mspeed)
    sleep(0.5)

    # Start wheels - Moves LEFT TURN 
    GPIO.output(M1F, GPIO.HIGH)
    GPIO.output(M2B, GPIO.HIGH)

    # Count steps and continue until completed steps
    while (steps > counter1 and steps > counter2):
        if (steps > counter1):
            GPIO.output(M1F, GPIO.HIGH)
            GPIO.output(M2B, GPIO.HIGH)
        else:
            GPIO.output(M1F, GPIO.LOW)
            GPIO.output(M2B, GPIO.LOW)
        if (steps > counter2):
            GPIO.output(M1F, GPIO.HIGH)
            GPIO.output(M2B, GPIO.HIGH)
        else:
            GPIO.output(M1F, GPIO.LOW)
            GPIO.output(M2B, GPIO.LOW)
    
    # Turn off PWM 
    sleep(0.5)
    power_off()

    # reset counters to zero 
    counter_reset()
########################################

def right_turn(steps, mspeed): 
    # reset counters to zero 
    counter_reset()

    # Begin the PWM Signal, setting motor speed
    PWM_RIGHT.start(mspeed)
    PWM_LEFT.start(mspeed)
    sleep(0.5)

    # Start wheels - Moves RIGHT TURN 
    GPIO.output(M1B, GPIO.HIGH)
    GPIO.output(M2F, GPIO.HIGH)

    # Count steps and continue until completed steps
    while (steps > counter1 and steps > counter2):
        if (steps > counter1):
            GPIO.output(M1B, GPIO.HIGH)
            GPIO.output(M2F, GPIO.HIGH)
        else:
            GPIO.output(M1B, GPIO.LOW)
            GPIO.output(M2F, GPIO.LOW)
        if (steps > counter2):
            GPIO.output(M1B, GPIO.HIGH)
            GPIO.output(M2F, GPIO.HIGH)
        else:
            GPIO.output(M1B, GPIO.LOW)
            GPIO.output(M2F, GPIO.LOW)
    
    # Turn off PWM 
    sleep(0.5)
    power_off()

    # reset counters to zero 
    counter_reset()  
#############################################

# Call Startup_CALIBRATION()
def startup_calibration():
    move_forward(convert_cm_to_steps(50), 99)
    sleep(1)
    reverse_dir(convert_cm_to_steps(50), 99)
    sleep(1) 
    reverse_dir(convert_cm_to_steps(25.4), 99)
    sleep(1) 
    move_forward(convert_cm_to_steps(25.4), 99)
    sleep(1)
    right_turn(15,99)
    sleep(1)
    left_turn(15,99)

###############################################
    '''
def straight():
    # Convert 3 feet (91.44 cm) to steps
    steps = convert_cm_to_steps(91.44)
    speed = 80
    move_forward(steps, speed)

def square():
    for _ in range(2):
	straight()
	sleep(1)
	right_turn(convert_cm_to_steps(20),80)
	sleep(1)
'''

###############################################
    
# States functions
def SW3callback(channel):
    sleep(1)
    global state
    global SW
    if (GPIO.input(SW[3])):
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
    else:
        state = DONT_MOVE

GPIO.add_event_detect(SW[3], GPIO.BOTH, callback=SW3callback, bouncetime=25)
    
###############################################
#### Main #### 
try:
    while(True):
        
        if (state == DONT_MOVE):
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif state == SINGLE:
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif state == MULTIPLE:
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif state == STRAIGHT:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif state == FIGURE_8:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif state == SQUARE:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif state == DEBUG:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.HIGH)
            startup_calibration()

except KeyboardInterrupt:
    counter_reset()
    GPIO.cleanup()
