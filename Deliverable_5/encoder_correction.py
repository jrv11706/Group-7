import RPi.GPIO as GPIO
from time import sleep

#===Pin Naming===# M1 = Left Side | M2 = Right Side
#================#
M1F = 6          # Enable Motor1 Forward
M1S = 13         # Signal to Drive Motor1
M1B = 19         # Enable Motor1 Backward
M2F = 22         # Enable Motor2 Forward
M2S = 17         # Signal to Drive Motor2
M2B = 27         # Enable Motor2 Backward
Mpins = { 6, 13, # Lists of motor pins to 
     19, 22, 17, #    iterate over
     27}         #
#----------------#
leftEnc  = 23    # Left wheel encoder (M1)
rightEnc = 18    # Right wheel encoder (M2)
#================#

#=============Pin Setup=============#
#===================================#
GPIO.setmode(GPIO.BCM)              # Set the numbering to the GPIO numbers
for pin in Mpins:                   # Iterate through all the pins
    GPIO.setup(pin, GPIO.OUT,       # Set each pin as an output
    pull_up_down=GPIO.PUD_OFF)      # Turn off the pull resistor
    GPIO.output(pin, GPIO.LOW)      # Set the output low to negate any defaults
#===================================#

GPIO.output(M1S, GPIO.HIGH)
GPIO.output(M1F, GPIO.HIGH)
GPIO.output(M2S, GPIO.HIGH)
GPIO.output(M2F, GPIO.HIGH)

sleep(1)

GPIO.output(M1S, GPIO.LOW)
GPIO.output(M1F, GPIO.LOW)
GPIO.output(M2S, GPIO.LOW)
GPIO.output(M2F, GPIO.LOW)

#===Clean Pins===#
#================#
GPIO.cleanup()
#================#