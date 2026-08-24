import RPi.GPIO as GPIO
from time import sleep

#====GPIO Initialization====#
#===========================#
GPIO.setmode(GPIO.BCM)      # Using GPIO# numbering
SW = [21, 20, 16, 12]       # Defines the GPIO used for DIP switches
LED = [14, 15, 18, 23, 24]  # Defines the GPIO used for LEDs and their order
m = [17, 22, 27, 26, 6, 19] # List of motor pin numbers to iterate thorugh
motor_right_s = 17          # Right wheel PWM
motor_right_f = 22          # Right wheel forward voltage
motor_right_b = 27          # Right wheel backward voltage
motor_left_s = 26           # Left wheel PWM
motor_left_f = 6            # Left wheel forward voltage
motor_left_b = 19           # Left wheel backward voltage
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
for pin in SW:                              # Sets all pins from switches
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_DOWN) #   as inputs with pull down resistors
                                            #
for pin in LED:                             # Sets all pins from LEDs
    GPIO.setup(pin, GPIO.OUT)               #   as outputs
    GPIO.output(pin, GPIO.LOW)              #   and sets them low
                                            #
for pin in m:                               # Sets all pins for Motors
    GPIO.setup(pin, GPIO.OUT)               #   as outputs
    GPIO.output(pin, GPIO.LOW)              #   and sets them low
                                            #
motor_right_pwm = GPIO.PWM(motor_right_s, 5)# Sets up right wheel pwm signal
motor_left_pwm = GPIO.PWM(motor_left_s, 5)  # Sets up left wheel pwm signal
                                            #
prevSW3 = GPIO.input(SW[3])                 # The last state of SW3
currSW3 = GPIO.input(SW[3])                 # The current state of SW3
#===========================================#

#====================Motor Functions====================#
# Sets up the direction pins for a given direction.     #
# or                                                    #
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

#=====Main Program Loop=====#
#===========================#
try:                        #
    while (True):           # 
                            #
        currSW3 = GPIO.input(SW[3])
                            #
    #==================State Assignment==================#
    # This code controls which state is stored in the    #
    # state variable based on the DIP switches.          #
    #====================================================#
        if ((currSW3 == 1) and (prevSW3 == 0)):          # When the "GO" Switch is HIGH
            switches = (GPIO.input(SW[0])                # Capture SW0
                    + (GPIO.input(SW[1]) * 10)           # Capture SW1 and digit shift
                    + (GPIO.input(SW[2]) * 100)          # ...
                    + (GPIO.input(SW[3]) * 1000))        # ...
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
        if (state == DONT_MOVE):                    #
            GPIO.output(LED[0], GPIO.LOW)           #
            GPIO.output(LED[1], GPIO.LOW)           #
            GPIO.output(LED[2], GPIO.LOW)           #
            GPIO.output(LED[3], GPIO.LOW)           #
            GPIO.output(LED[4], GPIO.LOW)           #
                                                    #
        elif (state == SINGLE):                     #
            GPIO.output(LED[0], GPIO.LOW)           #
            GPIO.output(LED[1], GPIO.HIGH)          #
            GPIO.output(LED[2], GPIO.LOW)           #
            GPIO.output(LED[3], GPIO.LOW)           #
            GPIO.output(LED[4], GPIO.LOW)           #
                                                    #
        elif (state == MULTIPLE):                   #
            GPIO.output(LED[0], GPIO.LOW)           #
            GPIO.output(LED[1], GPIO.HIGH)          #
            GPIO.output(LED[2], GPIO.HIGH)          #
            GPIO.output(LED[3], GPIO.LOW)           #
            GPIO.output(LED[4], GPIO.LOW)           #
                                                    #
        elif (state == STRAIGHT):                   #
            GPIO.output(LED[0], GPIO.HIGH)          #
            GPIO.output(LED[1], GPIO.LOW)           #
            GPIO.output(LED[2], GPIO.LOW)           #
            GPIO.output(LED[3], GPIO.LOW)           #
            GPIO.output(LED[4], GPIO.LOW)           #
            direction_forward()                     # Setup the pins to move forward
            run_pwm(right_dutyCycle = 88,           # Runs the PWM pins with 
                    left_dutyCycle = 86,            # 90% duty cycle for 
                    duration = 4.77)                # 4.77 seconds
            direction_clear()                       # Turns off the directional pins
            state = DONT_MOVE                       # Returns to IDLE state after running
                                                    #
        elif (state == FIGURE_8):                   #
            GPIO.output(LED[0], GPIO.HIGH)          #
            GPIO.output(LED[1], GPIO.LOW)           #
            GPIO.output(LED[2], GPIO.HIGH)          #
            GPIO.output(LED[3], GPIO.LOW)           #
            GPIO.output(LED[4], GPIO.LOW)           #
            for i in range (0, 2, 1):               #
                direction_forward()                 # Setup the pins to move forward
                run_pwm(right_dutyCycle = 90,       # Runs the PWM pins with 
                        left_dutyCycle = 90,        # 90% duty cycle for 
                        duration = 4.45 + (0.2 * i))# 5 isha seconds
                sleep(3)                            # Time to adjust
                direction_forward()                 # Sets pins to turn right-ish
                run_pwm(right_dutyCycle = 60,       # Runs the PWM pins with 
                        left_dutyCycle = 100,       # 100% duty cycle for 
                        duration = 6.35 + (0.4 * i))# 6 ish seconds
                sleep(3)                            # Time to adjust
                direction_forward()                 # Setup the pins to move forward
                run_pwm(right_dutyCycle = 90,       # Runs the PWM pins with 
                        left_dutyCycle = 90,        # 90% duty cycle for 
                        duration = 4.45 + (0.2 * i))# 5 ish seconds
                sleep(3)                            # Time to adjust
                direction_forward()                 # Sets pins to turn left-ish
                run_pwm(right_dutyCycle = 100,      # Runs the PWM pins with 
                        left_dutyCycle = 60,        # 100% duty cycle for 
                        duration = 6.30 + (0.4 * i))# 6 ish seconds
                sleep(3)                            # Time to adjust
            direction_clear()                       # Turns off the directional pins
            state = DONT_MOVE                       # Returns to IDLE state after running
                                                    #
        elif (state == SQUARE):                     #
            GPIO.output(LED[0], GPIO.HIGH)          #
            GPIO.output(LED[1], GPIO.LOW)           #
            GPIO.output(LED[2], GPIO.LOW)           #
            GPIO.output(LED[3], GPIO.HIGH)          #
            GPIO.output(LED[4], GPIO.LOW)           #
            for i in range(0, 8, 1):                #
                direction_forward()                 # Setup the pins to move forward
                run_pwm(right_dutyCycle = 90,       # Runs the PWM pins with 
                        left_dutyCycle = 88,        # 90% duty cycle for
                        duration = 4.58 + (0.1 * i))# 5 seconds
                sleep(3)                            # Time to adjust
                direction_right()                   # Sets pins to turn right
                run_pwm(right_dutyCycle = 90,       # Runs the PWM pins with
                        left_dutyCycle = 90,        # 90% duty cycle for
                        duration = 1.05)            # 1.2 seconds
                sleep(3)                            # Time to adjust
            direction_clear()                       # Turns off the directional pins
            state = DONT_MOVE                       # Returns to IDLE state after running
                                                    #
        elif (state == DEBUG):                      #
            GPIO.output(LED[0], GPIO.HIGH)          #
            GPIO.output(LED[1], GPIO.HIGH)          #
            GPIO.output(LED[2], GPIO.HIGH)          #
            GPIO.output(LED[3], GPIO.HIGH)          #
            GPIO.output(LED[4], GPIO.HIGH)          #
    #===============================================#
                            #
        prevSW3 = currSW3   # Advances the queue
        sleep(0.1)          #
                            #
except KeyboardInterrupt:   #
    GPIO.cleanup()          # Cleanup the GPIO on program end
#===========================#
