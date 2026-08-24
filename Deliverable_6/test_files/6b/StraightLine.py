import RPi.GPIO as GPIO
from time import perf_counter
from time import sleep

counter = 0

# Define motor pins
M2F = 6   # Motor 2 Forward (Left Wheel)
M2S = 26  # Motor 2 Speed (Enable - PWM)
M2B = 19  # Motor 2 Backward
M1F = 22  # Motor 1 Forward (Right Wheel)
M1S = 17  # Motor 1 Speed (Enable - PWM)
M1B = 27  # Motor 1 Backward

# Define Encoder Pins
ENCR = 18 # Motor 1 (Right) Encoder
ENCL = 23 # Motor 2 (Left) Encoder

GPIO.setmode(GPIO.BCM)

# Set up motor control pins as outputs
motor_pins = [M1F, M1S, M1B, M2F, M2S, M2B]
enc_pins = [ENCL, ENCR]
for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)
for pin in enc_pins:
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_OFF)

# Set up PWM (Frequency = 1000Hz)
PWM_RIGHT = GPIO.PWM(M1S, 25)
PWM_LEFT = GPIO.PWM(M2S, 25)

GPIO.output(M1F, GPIO.HIGH)
GPIO.output(M2F, GPIO.HIGH)

# Start with 0% duty cycle
#PWM_RIGHT.start(0)  
#PWM_LEFT.start(0)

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

'''
PWM_RIGHT.start(100)
PWM_LEFT.start(100)
sleep(0.5)
'''

# Begin the wheel movement
PWM_RIGHT.start(dcR)
timeRend = perf_counter()
PWM_LEFT.start(dcL)
timeLend = perf_counter()

try:
    while(True):
        sleep(0.000075)
        if (counter == 20000): #20000
            GPIO.cleanup()
            exit()
            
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
except KeyboardInterrupt:
    GPIO.cleanup()
