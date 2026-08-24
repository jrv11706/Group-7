import RPi.GPIO as GPIO     # Uses the RPi.GPIO Library to control GPIO
from time import sleep      # Time library lets us sleep the program

#---------GPIO Setup--------#
GPIO.setmode(GPIO.BCM)      # Uses the GPIO Pin numbering system
for i in range (2, 28, 1):  # For each GPIO Number (excluding reserved)
    GPIO.setup(i, GPIO.OUT, #
pull_up_down=GPIO.PUD_OFF)  # Set the pin to be an output and no pull down or up
    GPIO.output(i, GPIO.LOW)# Set every pin low as well
#---------------------------#

#-------------------------------------------#
# This array sets up the order of the pins  #
# on the GPIO tester hat.                   #
#-------------------------------------------#
Pin_Order = [                               #
     2, 14, 18, 23,  9,  8,     12, 16, 21, #
     3, 15, 27, 24, 25,  7,  5, 13, 26,     #
     4, 17, 22, 10, 11,      6, 19, 20      #
]                                           #
#-------------------------------------------#

#---------Blink Function--------#
# +INPUT pin:  The  number that #
# corresponds to the  GPIO  pin #
# to be blinked.                #
#-------------------------------#
def blinkLED(pin):              # Function Definition
    GPIO.output(pin, GPIO.HIGH) # Set the pin number to be ON
    sleep(0.5)                  # Makes the program wait 1/2 second
    GPIO.output(pin, GPIO.LOW)  # Set the pin number to be OFF
    sleep(0.5)                  # Makes the program wait 1/2 second
#-------------------------------#

#------Main Program-----#
sleep(5)                # Waits a little bit to avoid default startup states
for pins in Pin_Order:  # Iterates over every GPIO pin, IN ORDER
    blinkLED(pins)      # Runs the blinkLED function on each GPIO pin
                        #
GPIO.cleanup()          # Runs the cleanup service on the GPIO pins
#-----------------------#
