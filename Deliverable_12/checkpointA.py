import RPi.GPIO as GPIO
from time import sleep
import math
# import CoolCarMovementLibrary

#====GPIO Initialization====#
#===========================#
GPIO.setmode(GPIO.BCM)      # Using GPIO# numbering
sw = [21, 20, 16, 12]       # Defines the GPIO used for DIP switches
m = [17, 22, 27, 26, 6, 19] # List of motor pin numbers to iterate thorugh
motor_right_s = 17          # Right wheel PWM
motor_right_f = 22          # Right wheel forward voltage
motor_right_b = 27          # Right wheel backward voltage
motor_left_s = 26           # Left wheel PWM
motor_left_f = 6            # Left wheel forward voltage
motor_left_b = 19           # Left wheel backward voltage
bit_pins  = [23, 24, 25, 8] # order is bit 0, 1, 2, 3 (big endian)
bit_state = [0, 0, 0, 0]    # holding what each bit is set to'
C8cmp = 18                  # DAC is into pos (checks DAC > VALC8)
C6cmp = 15                  # DAC is into pos (checks DAC > VALC6)
bump_sw = 7                 # Bumper Switch to check when source is hit
#===========================#

#===State Declaration===#
# States are stored in  #
# upper case to improve #
# code clarity.         #
#=======================#
DONT_MOVE = 0           # Idle state
SINGLE = 1              # Locate a single frequency
MULTIPLE = 2            # Traverse between two frequencies
STRAIGHT = 3            # Move in a straight 3ft line
FIGURE_8 = 4            # Make two 3ft figure eights
SQUARE = 5              # Make two 3ft squares
DEBUG = 6               # Enter debug mode (currently calibration)
                        #
state = DONT_MOVE       # Initialize to a default idle state
#=======================#

#==============Setup GPIO Pins==============#
#===========================================#

for pin in sw:                              # Sets all pins from switches
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_DOWN) #   as inputs with pull down resistors
                                            #
for pin in m:                               # Sets all pins for Motors
    GPIO.setup(pin, GPIO.OUT)               #   as outputs
    GPIO.output(pin, GPIO.LOW)              #   and sets them low
                                            #
motor_right_pwm = GPIO.PWM(motor_right_s, 5)# Sets up right wheel pwm signal
motor_left_pwm = GPIO.PWM(motor_left_s, 5)  # Sets up left wheel pwm signal'
                                            #
for pin in bit_pins:                        # Sets all pins for ADC
    GPIO.setup(pin, GPIO.OUT)               #   as outputs
    GPIO.output(pin, GPIO.LOW)              #   and sets them low
                                            #
GPIO.setup(C8cmp, GPIO.IN, GPIO.PUD_OFF)    # Sets the comparator pin as input [Hardware already is pulled up]
GPIO.setup(C6cmp, GPIO.IN, GPIO.PUD_OFF)    # Sets the comparator pin as input [Hardware already is pulled up]
GPIO.setup(bump_sw, GPIO.IN, GPIO.PUD_DOWN) # Sets the bump switch pin as input
                                            #
prevSW3 = GPIO.input(sw[3])                 # The last state of SW3
currSW3 = GPIO.input(sw[3])                 # The current state of SW3
#===========================================#

#====================Motor Functions====================#
# Sets up the direction pins for a given direction.     #
#           or                                          #
# Runs a specified PWM for a specific duration.         #
#=======================================================#
def direction_forward():                                #
    GPIO.output(motor_right_f, GPIO.HIGH)               #
    GPIO.output(motor_right_b, GPIO.LOW)                #
    GPIO.output(motor_left_f, GPIO.HIGH)                #
    GPIO.output(motor_left_b, GPIO.LOW)                 #
                                                        #
def direction_backward():                               #
    GPIO.output(motor_right_f, GPIO.LOW)                #
    GPIO.output(motor_right_b, GPIO.HIGH)               #
    GPIO.output(motor_left_f, GPIO.LOW)                 #
    GPIO.output(motor_left_b, GPIO.HIGH)                #
                                                        #
def direction_right():                                  #
    GPIO.output(motor_right_f, GPIO.LOW)                #
    GPIO.output(motor_right_b, GPIO.HIGH)               #
    GPIO.output(motor_left_f, GPIO.HIGH)                #
    GPIO.output(motor_left_b, GPIO.LOW)                 #
                                                        #
def direction_left():                                   #
    GPIO.output(motor_right_f, GPIO.HIGH)               #
    GPIO.output(motor_right_b, GPIO.LOW)                #
    GPIO.output(motor_left_f, GPIO.LOW)                 #
    GPIO.output(motor_left_b, GPIO.HIGH)                #
                                                        #
def direction_clear():                                  #
    GPIO.output(motor_right_f, GPIO.LOW)                #
    GPIO.output(motor_right_b, GPIO.LOW)                #
    GPIO.output(motor_left_f, GPIO.LOW)                 #
    GPIO.output(motor_left_b, GPIO.LOW)                 #
                                                        #
def run_pwm(right_dutyCycle, left_dutyCycle, duration): #
    motor_right_pwm.start(right_dutyCycle)              #
    motor_left_pwm.start(left_dutyCycle)                #
    sleep(duration)                                     #
    motor_right_pwm.stop()                              #
    motor_left_pwm.stop()                               #
#=======================================================#

#==================ADC Functions================#
def approximate(cmpPin):                        #
    GPIO.output(bit_pins[3], GPIO.LOW)          # Resets the bit values
    GPIO.output(bit_pins[2], GPIO.LOW)          #
    GPIO.output(bit_pins[1], GPIO.LOW)          #
    GPIO.output(bit_pins[0], GPIO.LOW)          #
    for i in range(3, -1, -1):                  # iterates through the Successive Bit Algorithm
        bit_state[i] = 1                        # (set MSB high and compare)
        GPIO.output(bit_pins[i], GPIO.HIGH)     #
        sleep(0.1)                              #
        if (GPIO.input(cmpPin)):                #
            bit_state[i] = 0                    #
            GPIO.output(bit_pins[i], GPIO.LOW)  #
    return ((bit_state[0] * 1) +                # Returns the decimal value of the binary
            (bit_state[1] * 2) +                #
            (bit_state[2] * 4) +                #
            (bit_state[3] * 8))                 #
                                                #
def findAverage(cmpPin):                        # Takes an average of 5 approximations to alleviate noise
    data1 = approximate(cmpPin)                 #
    data2 = approximate(cmpPin)                 #
    data3 = approximate(cmpPin)                 #
    return ((data1 + data2 + data3 ) / 3)       #
                                                #
def findAbsMax(cmpPin):                         # Finds maximum value on ADC
    currMax = 0                                 #
    for i in range(0, 25, 1):                   #
        value = findAverage(cmpPin)             # Records value
        if (value > currMax):                   # Saves the higher value.
            currMax = value                     #
        direction_right()                       # Spins to make full circle
        run_pwm(right_dutyCycle=90,             #
                left_dutyCycle=90,              #
                duration=0.2)                   #
        direction_clear()                       #
        sleep(0.05)                             #
        if (not GPIO.input(bump_sw)):           # Exit this if the bump is pressed
            break                               # Makes for quick bump sw test
    print(currMax)
    return currMax                              #
#===============================================#

#=====Main Program Loop=====#
#===========================#
try:                        #
    while (True):           # 
                            #
        currSW3 = GPIO.input(sw[3])
                            #
    #==================State Assignment==================#
    # This code controls which state is stored in the    #
    # state variable based on the DIP switches.          #
    #====================================================#
        if ((currSW3 == 1) and (prevSW3 == 0)):          # When the "GO" Switch is HIGH
            switches = (GPIO.input(sw[0])                # Capture SW0
                    + (GPIO.input(sw[1]) * 10)           # Capture SW1 and digit shift
                    + (GPIO.input(sw[2]) * 100)          # ...
                    + (GPIO.input(sw[3]) * 1000))        # ...
            if (switches == 1000):                       # "Case" Statement for Switch positions
                state = SINGLE                           #
            elif (switches == 1001):                     #
                state = MULTIPLE                         #
            elif (switches == 1100):                     #
                state = STRAIGHT                         #  
            elif (switches == 1101):                     #
                state = FIGURE_8                         #
            elif (switches == 1110):                     #
                state = SQUARE                           #
            elif (switches == 1111):                     #
                state = DEBUG                            #
            else:                                        #
                state = DONT_MOVE                        #
            sleep(3)                                     # Rest period before things happen
        else:                                            # Catch any weird/unknown cases with a default
            state = DONT_MOVE                            #
    #====================================================#
                            #
                            #
                            #
    #============Individual state code==============#
    # Runs different code dependant on the state.   #
    #===============================================#
        if   (state == DONT_MOVE):                  #
            pass                                    #
                                                    #
        elif (state == SINGLE):                     #
            maxVal = findAbsMax(C8cmp)              # Finds what the maximum value is
            Average1 = findAverage(C8cmp)           # Takes value pointing forward
            direction_left()                        # Turns left 1 step
            run_pwm(right_dutyCycle = 90,           #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
            Average2 = findAverage(C8cmp)           # Takes new value
            while (((Average2 >= Average1) or (Average1 < (maxVal - 1.0))) and (GPIO.input(bump_sw))):
                direction_left()                    # Repeats left steps until the value decreases and is close to the maximum
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
                Average1 = Average2                 #
                Average2 = findAverage(C8cmp)       #
            while (True):                           # Does the same process turning right steps
                direction_right()                   #
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
                Average1 = Average2                 #
                Average2 = findAverage(C8cmp)       #
                if ((not (Average2 >= Average1) and (Average1 > (maxVal - 1.0))) or (not GPIO.input(bump_sw))):
                    break                           #
            direction_left()                        # Take one step back to the left
            run_pwm(right_dutyCycle = 90,           #
                    left_dutyCycle = 90,            #
                    duration = 0.1)                 #
            while (GPIO.input(bump_sw)):            # Drive forward until the bump switch is hit
                direction_forward()                 #
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
            direction_clear()                       #
            state = DONT_MOVE                       #
                                                    #
        elif (state == MULTIPLE):                   #
            forwardCount = 0                        #
            maxC8Val = findAbsMax(C8cmp)            # Finds what the maximum value is
            Average1 = findAverage(C8cmp)           # Takes value pointing forward
            direction_left()                        # Turns left 1 step
            run_pwm(right_dutyCycle = 90,           #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
            Average2 = findAverage(C8cmp)           # Takes new value
            while (((Average2 >= Average1) or (Average1 < (maxC8Val - 1.0))) and (GPIO.input(bump_sw))):
                direction_left()                    # Repeats left steps until the value decreases and is close to the maximum
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
                Average1 = Average2                 #
                Average2 = findAverage(C8cmp)       #
            while (True):                           # Does the same process turning right steps
                direction_right()                   #
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
                Average1 = Average2                 #
                Average2 = findAverage(C8cmp)       #
                if ((not (Average2 >= Average1) and (Average1 > (maxC8Val - 1.0))) or (not GPIO.input(bump_sw))):
                    break                           #
            direction_left()                        # Take one step back to the left
            run_pwm(right_dutyCycle = 90,           #
                    left_dutyCycle = 90,            #
                    duration = 0.1)                 #
            while (GPIO.input(bump_sw)):            # Drive forward until the bump switch is hit
                direction_forward()                 #
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
                forwardCount = forwardCount + 1     #
            direction_clear()                       #
            for i in range(forwardCount):           #
                direction_backward()                #
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #                        
            # C6 time                               #
            forwardCount = 0                        #
            maxC6Val = findAbsMax(C6cmp)            # Finds what the maximum value is
            Average1 = findAverage(C6cmp)           # Takes value pointing forward
            direction_left()                        # Turns left 1 step
            run_pwm(right_dutyCycle = 90,           #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
            Average2 = findAverage(C6cmp)           # Takes new value
            while (((Average2 >= Average1) or (Average1 < (maxC6Val - 1.0))) and (GPIO.input(bump_sw))):
                direction_left()                    # Repeats left steps until the value decreases and is close to the maximum
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
                Average1 = Average2                 #
                Average2 = findAverage(C6cmp)       #
            while (True):                           # Does the same process turning right steps
                direction_right()                   #
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
                Average1 = Average2                 #
                Average2 = findAverage(C6cmp)       #
                if ((not (Average2 >= Average1) and (Average1 > (maxC6Val - 1.0))) or (not GPIO.input(bump_sw))):
                    break                           #
            direction_left()                        # Take one step back to the left
            run_pwm(right_dutyCycle = 90,           #
                    left_dutyCycle = 90,            #
                    duration = 0.1)                 #
            while (GPIO.input(bump_sw)):            # Drive forward until the bump switch is hit
                direction_forward()                 #
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #
                forwardCount = forwardCount + 1     #
            direction_clear()                       #
            for i in range(forwardCount):           #
                direction_backward()                #
                run_pwm(right_dutyCycle = 90,       #
                    left_dutyCycle = 90,            #
                    duration = 0.2)                 #                        
            state = DONT_MOVE                       #
                                                    #
        elif (state == STRAIGHT):                   #
            direction_forward()                     # Setup the pins to move forward
            run_pwm(right_dutyCycle = 88,           # Runs the PWM pins with 
                    left_dutyCycle = 86,            # 90% duty cycle for 
                    duration = 4.77)                # 4.77 seconds
            direction_clear()                       # Turns off the directional pins
            state = DONT_MOVE                       # Returns to IDLE state after running
                                                    #
        elif (state == FIGURE_8):                   #
            for i in range (0, 2, 1):               #
                direction_forward()                 # Setup the pins to move forward
                run_pwm(right_dutyCycle = 90,       # Runs the PWM pins with 
                        left_dutyCycle = 90,        # 90% duty cycle for 
                        duration = 3.35)            # 5 isha seconds
                sleep(3)                            # Time to adjust
                direction_forward()                 # Sets pins to turn right-ish
                run_pwm(right_dutyCycle = 60,       # Runs the PWM pins with 
                        left_dutyCycle = 100,       # 100% duty cycle for 
                        duration = 5.35)            # 6 ish seconds
                sleep(3)                            # Time to adjust
                direction_forward()                 # Setup the pins to move forward
                run_pwm(right_dutyCycle = 90,       # Runs the PWM pins with 
                        left_dutyCycle = 90,        # 90% duty cycle for 
                        duration = 3.70)            # 5 ish seconds
                sleep(3)                            # Time to adjust
                direction_forward()                 # Sets pins to turn left-ish
                run_pwm(right_dutyCycle = 100,      # Runs the PWM pins with 
                        left_dutyCycle = 60,        # 100% duty cycle for 
                        duration = 5.00)            # 6 ish seconds
                sleep(3)                            # Time to adjust
            direction_clear()                       # Turns off the directional pins
            state = DONT_MOVE                       # Returns to IDLE state after running
                                                    #
        elif (state == SQUARE):                     #
            for i in range(0, 8, 1):                #
                direction_forward()                 # Setup the pins to move forward
                run_pwm(right_dutyCycle = 90,       # Runs the PWM pins with 
                        left_dutyCycle = 88,        # 90% duty cycle for
                        duration = 3 + (0.1 * i))   # 5 seconds
                sleep(3)                            # Time to adjust
                direction_right()                   # Sets pins to turn right
                run_pwm(right_dutyCycle = 90,       # Runs the PWM pins with
                        left_dutyCycle = 90,        # 90% duty cycle for
                        duration = 0.52)            # 1.2 seconds
                sleep(3)                            # Time to adjust
            direction_clear()                       # Turns off the directional pins
            state = DONT_MOVE                       # Returns to IDLE state after running
                                                    #
        elif (state == DEBUG):                      #
            while (True):
                print("C6 value:")
                print(findAverage(C6cmp))
                print("C8 value:")
                print(findAverage(C8cmp))
                print()
    #===============================================#
                            #
        prevSW3 = currSW3   # Advances the queue
        sleep(0.1)          #
                            #
except KeyboardInterrupt:   #
    GPIO.cleanup()          # Cleanup the GPIO on program end
#===========================#