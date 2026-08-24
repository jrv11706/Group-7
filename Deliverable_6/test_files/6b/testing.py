# # Deliverable 6 
# # this script describes the movement of the raspberry pi in different configurations 
# # Desgin Methodology
# # Edwin - Group 7
# updated version 10FEB2025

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


#GPIO.add_event_detect(ENCR, GPIO.RISING, callback=motor1_pulse, bouncetime=1000)
#GPIO.add_event_detect(ENCL, GPIO.RISING, callback=motor2_pulse, bouncetime=1000)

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
    if (counter1 != counter2):
        print('not yet')
    elif (counter1 == counter2): 
        print('Counters are equal')
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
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
    # power_off()

    '''while (steps > counter1 and steps > counter2):
        if (steps > counter1):
            GPIO.output(M1F, GPIO.HIGH)
            GPIO.output(M2F, GPIO.HIGH)
        else:
            GPIO.output(M1F, GPIO.LOW)
            GPIO.output(M2F, GPIO.LOW)
            counter1 = 0 
            print("Motor 1 is now off") 
        if (steps > counter2 or counter1 == counter2):
            GPIO.output(M1F, GPIO.HIGH)
            GPIO.output(M2F, GPIO.HIGH)
        else:
            GPIO.output(M1F, GPIO.LOW)
            GPIO.output(M2F, GPIO.LOW)
            counter2 = 0 
            '''
                
    '''
    while steps > counter1 and steps > counter2:
        if counter1 > counter2:
             PWM_RIGHT.ChangeDutyCycle(mspeed - 2)
             PWM_LEFT.ChangeDutyCycle(mspeed + 2)
        elif counter2 > counter1:
             PWM_RIGHT.ChangeDutyCycle(mspeed + 2)
             PWM_LEFT.ChangeDutyCycle(mspeed -2)
             '''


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
    if (counter1 != counter2):
        print('not yet')
    elif (counter1 == counter2): 
        print('Counters are equal') 
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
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
    counter1 = 0
    counter2 = 0
    print("End Reversing") 
'''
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
'''


########################################
def left_turn(steps, mspeed): 
    print("Left Turning")
    print("Resetting Steps") 
    global counter1, counter2
    
    # Align counters, create a setpoint
    if (counter1 != counter2):
        counter1 = counter2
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
        
    while (steps > counter1 and steps > counter2):
        GPIO.output(M1F, GPIO.HIGH)
        GPIO.output(M2B, GPIO.HIGH)
    if (counter1 != counter2):
        print('not yet')
    elif (counter1 == counter2): 
        print('Counters are equal') 
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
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
    counter1 = 0
    counter2 = 0
    print("End Left Turn") 
    
    
    '''
    while (steps > counter1 and steps > counter2):
        GPIO.output(M1F, GPIO.HIGH)
        GPIO.output(M2B, GPIO.HIGH)
    if (counter1 != counter2):
        counter1 = counter2
        print('not yet')
    elif (counter1 == counter2): 
        print('Counters are now equal') 
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        counter1 = 0
        counter2 = 0
        '''

'''    while (steps > counter1 and steps > counter2):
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
'''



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
    if (counter1 != counter2):
        print('not yet')
    elif (counter1 == counter2): 
        print('Counters are equal') 
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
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
    GPIO.output(M1F, GPIO.LOW)
    GPIO.output(M2F, GPIO.LOW)
    counter1 = 0
    counter2 = 0
    print("End Right Turn") 
    
    '''
    
    while (steps > counter1 and steps > counter2):
        GPIO.output(M1B, GPIO.HIGH)
        GPIO.output(M2F, GPIO.HIGH)
    if (counter1 != counter2):
        counter1 = counter2
    elif (counter1 == counter2): 
        print('Counters are now equal') 
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        counter1 = 0
        counter2 = 0
    '''
    '''
    # Count steps and continue until completed steps
    while (steps > counter1 and steps > counter2):
        GPIO.output(M1B, GPIO.HIGH)
        GPIO.output(M2F, GPIO.HIGH)
    if (counter1 != counter2):
        counter1 = counter2
    else:
        print('Turning off the motors and setting the counters back to zero') 
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        GPIO.output(M1B, GPIO.LOW)
        GPIO.output(M2F, GPIO.LOW)
        counter1 = 0
        counter2 = 0
        '''
    
    
    
    
'''    while (steps > counter1 and steps > counter2):
        if (steps > counter1 and steps > counter2):
            GPIO.output(M1B, GPIO.HIGH)
            GPIO.output(M2F, GPIO.HIGH)
            GPIO.output(M1B, GPIO.HIGH)
            GPIO.output(M2F, GPIO.HIGH)
        else:
            GPIO.output(M1B, GPIO.LOW)
            GPIO.output(M2F, GPIO.LOW)
            GPIO.output(M1B, GPIO.LOW)
            GPIO.output(M2F, GPIO.LOW)
'''            

#############################################

def adjust_motor_balance():
    """Adjust the PWM speed of the motors using encoder feedback to ensure straight driving."""
    global counter1, counter2
    counter1 = 0  # Reset encoder counters
    counter2 = 0
    
    left_speed = 99  # Initial speed settings
    right_speed = 99
    
    PWM_LEFT.start(left_speed)
    PWM_RIGHT.start(right_speed)
    
    sleep(0.5)  # Allow encoders to register movement
    
    # Check encoder counts and adjust speed dynamically
    if counter1 > counter2:
        right_speed += 2  # Increase right wheel speed if left moves faster
    elif counter2 > counter1:
        left_speed += 2  # Increase left wheel speed if right moves faster
    
    PWM_LEFT.ChangeDutyCycle(left_speed)
    PWM_RIGHT.ChangeDutyCycle(right_speed)


###############################################
def straight():
   # global state
    sleep(1.5)
    # Convert 3 feet (91.44 cm) to steps
    move_forward(convert_cm_to_steps(91.44), 85)
    sleep(5)
    reverse_dir(convert_cm_to_steps(91.44), 85)
    sleep(5)
    print("Going Straight") 
#################################################
'''
def square():
    my_square = ['A', 'B', 'C', 'D'] 
    # Move in a square pattern (each side 3ft, turn with one wheel)
    for leg in my_square:  # Repeat for 4 sides
        straight()
        sleep(1)  # Pause before turning
        right_turn(convert_cm_to_steps(20), 80)  # Turn right using only one wheel
        sleep(1)  # Pause after turning
    print("Square Turn") 
'''
###############################################
##################MOVEMENTS###################

def myRightTurn():
    #print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(1) 
    print("FUNCTION: RIGHT TURN") 
    # Run right motor for a long time to perform the Right turn Calibration
    right_turn(convert_cm_to_steps(1), 99)
    sleep(2) 
    
###################################

def myLeftTurn(): 
    print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(1) 
    print("FUNCTION: RIGHT TURN") 
    # Run right motor for a long time to perform the Right turn Calibration
    left_turn(convert_cm_to_steps(1), 99)
    sleep(2) 
    
####################################

def square(): 
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(2), 99)
    sleep(1)
    myRightTurn()
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(2), 99)
    sleep(1)
    myRightTurn()
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(2), 99)
    sleep(1)
    myRightTurn()
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(2), 99)
    sleep(1)

#########################################
######FUNCTION CALLS###### 

# This calls the function to move forward

# This calls the function to make a right turn

# This calls the function to make a left turn
 
# This calls the function to create a square
#square()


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
        elif (switches == 0000):  
            state = DONT_MOVE
        else: 
            print('Invalid State') 
    else:
        state = DONT_MOVE

GPIO.add_event_detect(SW[3], GPIO.BOTH, callback=SW3callback, bouncetime=1000)
GPIO.add_event_detect(ENCR, GPIO.RISING, callback=motor1_pulse, bouncetime=1000)
GPIO.add_event_detect(ENCL, GPIO.RISING, callback=motor2_pulse, bouncetime=1000)


############################################
# Call Startup_CALIBRATION()
def startup_calibration():
    '''
    print("Now Running Start up Calibration") 
    
    print("FUNCTION: FORWARD") 
    # Run motors for a Forward for a long time to warm up the motors 
    move_forward(convert_cm_to_steps(10), 99)
    sleep(3)
    
    print("FUNCTION: REVERSE") 
    # Run motors for a long time to perform the Reverse Calibration (Warm up the motors)
    reverse_dir(convert_cm_to_steps(10), 99)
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
    right_turn(convert_cm_to_steps(1), 99)
    sleep(2) 
    
    
    print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(convert_cm_to_steps(1), 99)
    sleep(2) 
    
    
    print("FUNCTION: LEFT TURN") 
    # Run left motor for a long time to perform the Left turn Calibration 
    left_turn(convert_cm_to_steps(1),99)
    sleep(2)
    '''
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
    '''
    print("FUNCTION: F-PULSE") 
    # Forward Pulse
    move_forward(5, 99)
    sleep(1) 
    
    
    power_off()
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

try:
    while(True):
        #startup_calibration()
        
        
        if (state == DONT_MOVE):
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif (state == SINGLE):
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif (state == MULTIPLE):
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif (state == STRAIGHT):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            straight()
            state = DONT_MOVE

        elif (state == FIGURE_8):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
            
        elif (state == SQUARE):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.LOW)
            square()
            
        elif (state == DEBUG):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.HIGH)
            startup_calibration()
        
        else:
            print("invalid state")
            state = DONT_MOVE
            
except KeyboardInterrupt:
    counter_reset(counter1, counter2)
    GPIO.cleanup()

#startup_calibration()
GPIO.cleanup()
print('GPIO Cleanup Finished')
