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
M2S = 26  # Motor 2 Speed (Enable - PWM)
M2B = 19  # Motor 2 Backward
M1F = 22  # Motor 1 Forward (Right Wheel)
M1S = 17  # Motor 1 Speed (Enable - PWM)
M1B = 27  # Motor 1 Backward

# Define Encoder Pins
ENCR = 10 # Motor 1 (Right) Encoder
ENCL = 9  # Motor 2 (Left) Encoder

GPIO.setmode(GPIO.BCM)

# Geometric Parameters 
disk_slots = 20 # each enconder contains 20 slits
wheeldiameter = 68 # diameter in millimeters 

# Add counters for each wheel- used to catch values when being read from sensor
counter1 = 0
counter2 = 0

# Set up motor control pins as outputs
motor_pins = [M1F, M1S, M1B, M2F, M2S, M2B]
enc_pins = [ENCL, ENCR]

for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

for pin in enc_pins: # Encoder pins pulled down to avoid floating signals
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_DOWN)

# Set up PWM (Frequency = 1000Hz)
PWM_RIGHT = GPIO.PWM(M1S, 1000)
PWM_LEFT = GPIO.PWM(M2S, 1000)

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
#### Main #### 
try:
    while(True):
        right_turn(20, 80)
        GPIO.cleanup()
        exit()
except KeyboardInterrupt:
    counter_reset()
    GPIO.cleanup()