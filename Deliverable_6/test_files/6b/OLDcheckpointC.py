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

# Geometric Parameters 
disk_slots = 20 # each enconder contains 20 slits
wheeldiameter = 68 # diameter in millimeters 

# Add counters for each wheel- used to catch values when being read from sensor
counter1 = 0
counter2 = 0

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
counter = 0

##############################################

# Set up motor control pins as outputs
motor_pins = [M1F, M1S, M1B, M2F, M2S, M2B]
enc_pins = [ENCL, ENCR]

for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

for pin in enc_pins: # Encoder pins pulled down to avoid floating signals
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_DOWN)

# Setting up encoder states for posedge
# Right side
currENCR = GPIO.input(ENCR)
prevENCR = 0
timeRstart = 0
timeRend = 0
timeRdelt = 0
dcR = 55

# Left side
currENCL = GPIO.input(ENCL)
prevENCL = 0
timeLstart = 0
timeLend = 0
timeLdelt = 0
dcL = 50

# Set up PWM (Frequency = 1000Hz)
PWM_RIGHT = GPIO.PWM(M1S, 4)
PWM_LEFT = GPIO.PWM(M2S, 4)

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

GPIO.add_event_detect(ENCR, GPIO.RISING, callback=motor1_pulse, bouncetime=18)
GPIO.add_event_detect(ENCL, GPIO.RISING, callback=motor2_pulse, bouncetime=18)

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
    global counter
    counter = 0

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

def dynamic_move(duration:int, direction:int, dutyCycleR:int, dutyCycleL:int):

    global dcL
    global dcR
    global timeRend
    global timeLend
    global prevENCL
    global prevENCR
    global currENCL
    global currENCR
    global counter
    global timeLdelt
    global timeRdelt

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
    timeRend = perf_counter()
    PWM_LEFT.start(dutyCycleL)
    timeLend = perf_counter()

    while(counter < duration):
        sleep(0.000075)
        
        # Right Encoder Check (SLOW)
        prevENCR = currENCR
        currENCR = GPIO.input(ENCR)
        if ((currENCR == 1) and (prevENCR == 0)):
            timeRstart = timeRend
            timeRend = perf_counter()
            timeRdelt = timeRend - timeRstart
            
        # Left Encoder Check (FAST)
        prevENCL = currENCL
        currENCL = GPIO.input(ENCL)
        if ((currENCL == 1) and (prevENCL == 0)):
            timeLstart = timeLend
            timeLend = perf_counter()
            timeLdelt = timeLend - timeLstart
                
            if (timeRdelt < timeLdelt):
                dcL += 1
                if (dcL > 100):
                    dcL = 100
                PWM_LEFT.ChangeDutyCycle(dcL)
                    
            if (timeRdelt > timeLdelt):
                dcL -= 1
                if (dcL < 0):
                    dcL = 0
                PWM_LEFT.ChangeDutyCycle(dcL)
             
        counter += 1

    power_off()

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

GPIO.add_event_detect(SW[3], GPIO.BOTH, callback=SW3callback, bouncetime=18)
    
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
            move_forward(convert_cm_to_steps(50), 99)
            state = DONT_MOVE

            
        elif state == FIGURE_8:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            sleep(3)
            dynamic_move(22750, FORWARD, 100, 100)
            sleep(1)

            
        elif state == SQUARE:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.LOW)
            sleep(3)
            dynamic_move(22750, FORWARD, 80, 80)
            sleep(1)
            dynamic_move(6500, RIGHT, 80, 80)
            sleep(1)
            dynamic_move(22750, FORWARD, 80, 80)
            sleep(1)
            dynamic_move(6500, RIGHT, 80, 80)
            sleep(1)
            dynamic_move(22750, FORWARD, 80, 80)
            sleep(1)
            dynamic_move(6500, RIGHT, 80, 80)
            sleep(1)
            dynamic_move(22750, FORWARD, 80, 80)
            sleep(1)
            dynamic_move(6500, RIGHT, 80, 80)
            sleep(1)
            state = DONT_MOVE
            
        elif state == DEBUG:
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.HIGH)
            sleep(3)
            startup_calibration()

except KeyboardInterrupt:
    counter_reset()
    GPIO.cleanup()
