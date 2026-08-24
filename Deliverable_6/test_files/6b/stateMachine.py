import RPi.GPIO as GPIO
from time import sleep

GPIO.setmode(GPIO.BCM)
SW = [12, 16, 20, 21]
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

prevSW3 = 0
currSW3 = 0
    
try:
    while (True):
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
        elif (state == DEBUG):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.HIGH)

        currSW3 = GPIO.input(SW[3])        
        
        if ((currSW3 == 0) and (prevSW3 == 1)):
            state = DONT_MOVE
        
        if ((currSW3 == 1) and (prevSW3 == 0)):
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
        
        prevSW3 = currSW3
        sleep(1)
        
except KeyboardInterrupt:
    GPIO.cleanup()
