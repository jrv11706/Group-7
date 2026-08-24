# # Deliverable 6 
# # this script describes the movement of the raspberry pi in different configurations 
# # Desgin Methodology
# # Edwin - Group 7
# initial version 10FEB2025
# updated version 05MAR2025
# uploaded to Github 10MAR2025

import RPi.GPIO as GPIO
from time import perf_counter
from time import sleep
import math

#GPIO.cleanup()
sleep(1)

# Define motor pins
M2F = 6   # Motor 2 Forward (Left Wheel)
M2S = 26  # Motor 2 Speed (Enable - PWM)
M2B = 19  # Motor 2 Backward
M1F = 22  # Motor 1 Forward (Right Wheel)
M1S = 17  # Motor 1 Speed (Enable - PWM)
M1B = 27  # Motor 1 Backward

# Define Encoder Pins
ENCR = 10 # Motor 1 (Right) Encoder
ENCL = 9 # Motor 2 (Left) Encoder

GPIO.setmode(GPIO.BCM)

# Geometric Parameters 
disk_slots = 20 # each enconder contains 20 slits
wheeldiameter = 68 # diameter in millimeters 

# Add counters for each wheel- used to catch values when being read from sensor
global counter1, counter2
counter1 = 0
counter2 = 0

##############State Controls#################
SW = [21, 20, 16, 12]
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
PWM_RIGHT = GPIO.PWM(M1S, 1000)
PWM_LEFT = GPIO.PWM(M2S, 1000)

#################### Reset Counter ###################

def counter_reset(m1, m2): 
    print("Resetting Counter") 
    global counter1, counter2
    counter1 = 0
    counter2 = 0 
    print('the first counter is at '+ f'{counter1}' + '\nthe second counter is at '+ f'{counter2}')

################### Event Detection ##################
# Interrupt Callback Functions 

def motor1_pulse(channel): 
    global counter1
    counter1 += 1
    rotation1 = (counter1 / disk_slots) * 60 # Calculates RPM form Motor1
    print('M1 Count: '+ f'{counter1}' + ', '+ f'{rotation1}' + ' RPM ')

def motor2_pulse(channel): 
    global counter2
    counter2 += 1
    rotation2 = (counter2 / disk_slots) * 60 # Calculates RPM form Motor2
    print('M2 Count: '+ f'{counter2}' + ',' + f'{rotation2}' + ' RPM ')

################## Define Functions #############################################
# Function to convert from centimeters to steps 


# Give number of centimeters you want the car to travel
def convert_cm_to_steps(cm): 
    global result
    result = 0 
    circumference = (( wheeldiameter * math.pi ) / 10) # calc the circumference
    cm_step = circumference / disk_slots
    result = round(cm / cm_step)
    print("Result is " + f'{result}') 
    return result # Returns the number of steps

# Reset the number of Steps, Essential for Each leg of the pattern or for each function call  
def reset_steps(curr_step): 
    print("Resetting the number of steps")
    result = 0
    print("Result = number of steps = length specified in " + f'{result}'+ ' cm') 


# Turn off the motors
def power_off():
    print("Powering Off") 
    PWM_RIGHT.stop()
    PWM_LEFT.stop()
    GPIO.output(M1F, GPIO.LOW)
    GPIO.output(M2F, GPIO.LOW)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2B, GPIO.LOW)

#########################################
# Function to move wheels forward 
def move_forward(steps, mspeed): 
    print("Moving Forward") 
 
    global counter1, counter2
# reset counters to zero 
    counter_reset(counter1, counter2)
    
# Align counters, create a setpoint
    if (counter1 != counter2):
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        counter1 = 0
        counter2 = 0

# Begin the PWM Signal, setting speed
    PWM_RIGHT.start(mspeed)
    PWM_LEFT.start(mspeed)
    sleep(0.5)
        
# Start wheels - Moves FORWARD 
    GPIO.output(M1F, GPIO.HIGH)
    GPIO.output(M2F, GPIO.HIGH)


# Count steps and continue until completed steps
    if (counter1 != counter2):
        counter1 = counter2 
        
    while (steps > counter1 and steps > counter2):
        GPIO.output(M1F, GPIO.HIGH)
        GPIO.output(M2F, GPIO.HIGH)
    counter1 = 0
    counter2 = 0


    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')
    # Turn off PWM 
    sleep(0.5)
    # reset counters to zero 
    counter_reset(counter1, counter2)
    # Resets steps back to zero 
    reset_steps(result) 
    # Turn off PWM then delay 1 sec to allow for the motors to spin down 
    print('stopping pwm and spinning down') 
    PWM_RIGHT.stop()
    PWM_LEFT.stop()
    sleep(1)
    GPIO.output(M1F, GPIO.LOW)
    GPIO.output(M2F, GPIO.LOW)
    print("End Forward") 
    ###############


#############################################
def reverse_dir(steps, mspeed): 
    print("Reversing") 
    print("Resetting Steps") 
    global counter1, counter2
    
    # Align counters, create a setpoint
    if (counter1 != counter2):
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        counter1 = 0
        counter2 = 0
    
    #reset counters to zero 
    counter_reset(counter1, counter2)
    # Begin the PWM Signal, setting speed
    PWM_RIGHT.start(mspeed)
    PWM_LEFT.start(mspeed)
    sleep(0.5)

    # Start wheels - Moves REVERSE 
    GPIO.output(M1B, GPIO.HIGH)
    GPIO.output(M2B, GPIO.HIGH)
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')

    # Count steps and continue until completed steps

    if (counter1 != counter2):
        counter1 = counter2 
        
    while (steps > counter1 and steps > counter2):
        GPIO.output(M1B, GPIO.HIGH)
        GPIO.output(M2B, GPIO.HIGH)
    counter1 = 0
    counter2 = 0
    
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')
    # Turn off PWM 
    sleep(0.5)
    # reset counters to zero 
    counter_reset(counter1, counter2)
    # Resets steps back to zero 
    reset_steps(result) 
    # Turn off PWM then delay 1 sec to allow for the motors to spin down 
    print('stopping pwm and spinning down') 
    PWM_RIGHT.stop()
    PWM_LEFT.stop()
    sleep(1)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2B, GPIO.LOW)
    counter1 = 0
    counter2 = 0
    print("End Reversing") 


########################################
def left_turn(steps, mspeed): 
    print("Left Turning")
    print("Resetting Steps") 
    global counter1, counter2
    
    # Align counters, create a setpoint
    if (counter1 != counter2):
        counter1 == counter2
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        counter1 = 0
        counter2 = 0

    # reset counters to zero 
    counter_reset(counter1, counter2)

    # Begin the PWM Signal, setting speed 
    PWM_RIGHT.start(mspeed)
    PWM_LEFT.start(mspeed)
    sleep(0.5)

    # Start wheels - Moves LEFT TURN 
    GPIO.output(M1F, GPIO.HIGH)
    GPIO.output(M2B, GPIO.HIGH)
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')


    # Count steps and continue until completed steps
    if (counter1 != counter2):
        counter1 = counter2 
        
    while (steps > counter2 and steps > counter1):
        GPIO.output(M2B, GPIO.HIGH)
        GPIO.output(M1F, GPIO.HIGH)
    counter1 = 0
    counter2 = 0
    
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')
    # Turn off PWM 
    sleep(0.5)
    # reset counters to zero 
    counter_reset(counter1, counter2)
    # Resets steps back to zero 
    reset_steps(result) 
    # Turn off PWM then delay 1 sec to allow for the motors to spin down 
    print('stopping pwm and spinning down')
    PWM_LEFT.stop()
    PWM_RIGHT.stop()
    sleep(1)
    GPIO.output(M2B, GPIO.LOW)
    GPIO.output(M1F, GPIO.LOW)
    counter2 = 0
    counter1 = 0
    print("End Left Turn") 
    
  
########################################

def right_turn(steps, mspeed): 
    print("Right Turning") 
    print("Resetting Steps") 
    global counter1, counter2
    
    # Align counters, create a setpoint
    if (counter1 != counter2):
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        counter1 = 0
        counter2 = 0

    # reset counters to zero 
    counter_reset(counter1, counter2)

    # Begin the PWM Signal, setting motor speed
    PWM_RIGHT.start(mspeed)
    PWM_LEFT.start(mspeed)
    sleep(0.5)

    # Start wheels - Moves RIGHT TURN 
    GPIO.output(M1B, GPIO.HIGH)
    GPIO.output(M2F, GPIO.HIGH)
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')
    
    # Count steps and continue until completed steps
    
    if (counter1 != counter2):
        counter1 = counter2 
        
    while (steps > counter1 and steps > counter2):
        GPIO.output(M1B, GPIO.HIGH)
        GPIO.output(M2F, GPIO.HIGH)
    counter1 = 0
    counter2 = 0
    
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')
    # Turn off PWM 
    sleep(0.5)
    # reset counters to zero 
    counter_reset(counter1, counter2)
    # Resets steps back to zero 
    print("Resetting Steps") 
    reset_steps(result) 
    # Turn off PWM then delay 1 sec to allow for the motors to spin down 
    print('stopping pwm and spinning down') 
    PWM_RIGHT.stop()
    PWM_LEFT.stop()
    sleep(1)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2F, GPIO.LOW)
    counter1 = 0
    counter2 = 0
    print("End Right Turn") 
############################
# Soft Left turn is a one wheel turn. Left turn means left wheel off, Right wheel on. used for figure 8 turns
def soft_left_turn(steps, mspeed): 
    print("Soft Left Turning")
    print("Resetting Steps") 
    global counter1, counter2
    
    # Align counters, create a setpoint
    if (counter1 != counter2):
        counter1 == counter2
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        counter1 = 0
        counter2 = 0

    # reset counters to zero 
    counter_reset(counter1, counter2)

    # Begin the PWM Signal, setting speed 
    PWM_RIGHT.start(mspeed)
    #PWM_LEFT.start(mspeed)
    #sleep(0.5)

    # Start wheels - Moves LEFT TURN 
    GPIO.output(M1F, GPIO.HIGH)
    #GPIO.output(M2B, GPIO.HIGH)
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')


    # Count steps and continue until completed steps
    if (counter1 != counter2):
        counter1 = counter2 
        
    while (steps > counter2 and steps > counter1):
        #GPIO.output(M2B, GPIO.HIGH)
        GPIO.output(M1F, GPIO.HIGH)
    counter1 = 0
    counter2 = 0
    
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')
    # Turn off PWM 
    #sleep(0.5)
    # reset counters to zero 
    counter_reset(counter1, counter2)
    # Resets steps back to zero 
    reset_steps(result) 
    # Turn off PWM then delay 1 sec to allow for the motors to spin down 
    print('stopping pwm and spinning down')
    PWM_LEFT.stop()
    PWM_RIGHT.stop()
    #sleep(1)
    GPIO.output(M2B, GPIO.LOW)
    GPIO.output(M1F, GPIO.LOW)
    counter2 = 0
    counter1 = 0
    print("End Soft Left Turn") 
    
#### Soft right turn is a one wheel turn, left wheel on and right wheel off, used for figure 8 turns
def soft_right_turn(steps, mspeed): 
    print("Soft Left Turning")
    print("Resetting Steps") 
    global counter1, counter2
    
    # Align counters, create a setpoint
    if (counter1 != counter2):
        counter1 == counter2
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        counter1 = 0
        counter2 = 0

    # reset counters to zero 
    counter_reset(counter1, counter2)

    # Begin the PWM Signal, setting speed 
    #PWM_RIGHT.start(mspeed)
    PWM_LEFT.start(mspeed)
    #sleep(0.5)

    # Start wheels - Moves Right TURN 
    #GPIO.output(M1B, GPIO.HIGH)
    GPIO.output(M2F, GPIO.HIGH)
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')


    # Count steps and continue until completed steps
    if (counter1 != counter2):
        counter1 = counter2 
        
    while (steps > counter2 and steps > counter1):
        #GPIO.output(M1B, GPIO.HIGH)
        GPIO.output(M2F, GPIO.HIGH)
    counter1 = 0
    counter2 = 0
    
    print(f'the first counter is at ' + f'{counter1}'+ '\nthe second counter is at ' + f'{counter2}')
    # Turn off PWM 
    #sleep(0.5)
    # reset counters to zero 
    counter_reset(counter1, counter2)
    # Resets steps back to zero 
    reset_steps(result) 
    # Turn off PWM then delay 1 sec to allow for the motors to spin down 
    print('stopping pwm and spinning down')
    PWM_LEFT.stop()
    PWM_RIGHT.stop()
    #sleep(1)
    GPIO.output(M2F, GPIO.LOW)
    GPIO.output(M1B, GPIO.LOW)
    counter2 = 0
    counter1 = 0
    print("End Soft Right Turn") 
###############################################
##################MOVEMENTS###################
    '''
def slightRightTurn():
    print("FUNCTION: slight RIGHT TURN") 
    # Run right motor for a long time to perform the Right turn Calibration
    right_turn(convert_cm_to_steps(1), 99)
    sleep(0.7)
'''
#################################    
def figureEightRightTurn():
    print("FUNCTION: Figure8 RIGHT TURN")
    # Calling the right turn function 3 times to complete a figure 8 turn
    turning_interval = 0
    while (turning_interval < 5):
        turning_interval += 1
        #right_turn(convert_cm_to_steps(1), 99)
        soft_right_turn(convert_cm_to_steps(1), 99)
        sleep(.5) 
    print('Figure 8 Right turn Ended') 
    
def figureEightLeftTurn():
    print("FUNCTION: Figure8 LEFT TURN")
    # Calling the Left turn function 3 times to complete a figure 8 turn
    turning_interval = 0
    while (turning_interval < 5):
        turning_interval += 1
        #left_turn(convert_cm_to_steps(1), 99)
        soft_left_turn(convert_cm_to_steps(1), 99)
        sleep(.5) 
    print('Figure 8 Left turn Ended') 
############################
def myRightTurn():
    #print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(1) 
    print("FUNCTION: RIGHT TURN") 
    # Run right motor for a long time to perform the Right turn Calibration
    right_turn(convert_cm_to_steps(3), 99)
    sleep(2) 
    
###################################

def myLeftTurn(): 
    print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(1) 
    print("FUNCTION: LEFT TURN") 
    # Run right motor for a long time to perform the Right turn Calibration
    left_turn(convert_cm_to_steps(3), 99)
    sleep(2) 
    
####################################

def square(): 
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(10), 99)
    sleep(1)
    myRightTurn()
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(10), 99)
    sleep(1)
    myRightTurn()
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(10), 99)
    sleep(1)
    myRightTurn()
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(10), 99)
    sleep(1)

#########################################
    
def figureEight():
    move_forward(convert_cm_to_steps(2), 99)
    sleep(1)
    figureEightRightTurn()
    sleep(1) 
    move_forward(convert_cm_to_steps(2), 99)
    sleep(1)
    figureEightLeftTurn()
    sleep(1) 
    print('Figure 8 Completed')
    

######FUNCTION CALLS###### 


GPIO.add_event_detect(ENCR, GPIO.RISING, callback=motor1_pulse, bouncetime=1000)
GPIO.add_event_detect(ENCL, GPIO.RISING, callback=motor2_pulse, bouncetime=1000)


############################################
# Call Startup_CALIBRATION()
def startup_calibration():
    
    print("Now Running Start up Calibration")
    figureEight()
    figureEight()
    '''
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(5), 99)
    sleep(3)
    
    print("FUNCTION: REVERSE") 
    # Run motors for a long time to perform the Reverse Calibration (Warm up the motors)
    reverse_dir(convert_cm_to_steps(5), 99)
    sleep(1) 
    
    print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(2) 
    
    print("FUNCTION: R-PULSE") 
    # Normal Calibration Reverse Pulse 
    reverse_dir(convert_cm_to_steps(1),99)
    sleep(2) 
    
    print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(2) 
    
    print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(2) 

    print("FUNCTION: RIGHT TURN") 
    # Run right motor for a long time to perform the Right turn Calibration
    right_turn(convert_cm_to_steps(3), 99)
    sleep(2) 
    
    print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(2) 
    
    print("FUNCTION: LEFT TURN") 
    # Run left motor for a long time to perform the Left turn Calibration 
    left_turn(convert_cm_to_steps(3),99)
    sleep(2)

    print("FUNCTION: F-PULSE") 
    # Start of normal Calibration Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(1)
    
    print("FUNCTION: R-PULSE") 
    # Normal Calibration Reverse Pulse 
    reverse_dir(convert_cm_to_steps(1),99)
    sleep(1) 
    
    print("FUNCTION: RIGHT TURN") 
    # Right Pulse 
    right_turn(convert_cm_to_steps(1),99)
    sleep(1) 
    
    print("FUNCTION: F-PULSE") 
    # Left Pulse 
    left_turn(convert_cm_to_steps(1),99)
    sleep(1) 
    
    print("FUNCTION: LEFT TURN") 
    # Left Pulse
    left_turn(convert_cm_to_steps(1),99)
    sleep(1)

    print("FUNCTION: R-PULSE") 
    # Right Pulse
    right_turn(convert_cm_to_steps(1),99)
    sleep(1) 
    
    print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(5, 99)
    sleep(1) 
    
    
##############################################
    reverse_dir(convert_cm_to_steps(25.4), 99)
    sleep(1) 
    move_forward(convert_cm_to_steps(25.4), 99)
    sleep(1)
    right_turn(15,99)
    sleep(1)
    left_turn(15,99)
    sleep(1)
    straight()
    sleep(2)
    move_forward(convert_cm_to_steps(50), 99)
    sleep(3)
    right_turn(15,99)
    sleep(1)
    '''

###############################################
#### Main #### 


startup_calibration()
GPIO.cleanup()
print('GPIO Cleanup Finished')

