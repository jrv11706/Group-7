import RPi.GPIO as GPIO
import csv
from time import perf_counter
from time import sleep

#===Pin Assignment===#
#====================#
motor_pin = 18       #
encoder_pin = 14     #
#====================#

#===============GPIO Setup===============#
#========================================#
GPIO.setmode(GPIO.BCM)                   # Sets the Pin numbering to the GPIO #
GPIO.setup(motor_pin, GPIO.OUT,          # Sets the motor pin as an output
            pull_up_down=GPIO.PUD_OFF)   # 
GPIO.setup(encoder_pin, GPIO.IN,         # Sets the encoder pin as an input
            pull_up_down=GPIO.PUD_OFF)   #
pwm_signal = GPIO.PWM(motor_pin, 1000)   # Sets up the PWM signal (1000 Hz for signal freq)
#========================================#

#===Internal Variables===#
#========================#
prev_state = 0           # Holds the last state of the optical encoder      \ to find the
current_state = 0        # Holds the current state of the optical encoder    \ rising edge
count = 0                # Number of "blips" or encoder readings
data = []                # Data to be written to the csv file
#========================#

#==================Data Collection Loop==================#
#========================================================#
for i in range(40, 100, 1):                              # iterator to loop through duty cycles (starts at 40% and reaches 99%, one by one)
    pwm_signal.start(i)                                  # starts the pwm_signal at the desired duty cycle (i)
    init_time = perf_counter()                           # stores the start time of the signal using the perf_counter
    count = 0                                            # resets the count variable (to be used for counting the wheel spinning)
    while (count < 20):                                  # this runs until the count reaches twenty (there are 20 holes on the disk)
        current_state = GPIO.input(encoder_pin)          # sets current state to what the sensor is reading
        if (prev_state == 0 and current_state == 1):     # checks for rising edge of sensor signal
            count += 1                                   # increments count since there was a sensor reading
        prev_state = current_state                       # shifts the queue of state variables (before looping)
    pwm_signal.stop()                                    # stops the signal inbetween duty cycles so that we have an accurate reading
    end_time = perf_counter()                            # records the ending time to see difference between start and stop
    timing = end_time - init_time                        # calculates the timing difference (in seconds)
    data.append({'duty cycle': i,                        # appends the duty cycle ran and the result to the data
                  'time per revolution': timing})        # 
#========================================================#

#======================Writing the Data=======================#
#=============================================================#
with open('DCsweep.csv', 'w') as csvfile:                     # opens the csvfile
    fieldnames = ['duty cycle', 'time per revolution']        # adds titles to the columns
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)   # instantiates the writier object, with arguments pointing to the file and fields
    writer.writeheader()                                      # writes the column titles to the file
    writer.writerows(data)                                    # writes the data to the file
#=============================================================#

GPIO.cleanup()  # Cleans up GPIO channels