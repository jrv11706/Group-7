import RPi.GPIO as GPIO
from time import sleep

GPIO.setmode(GPIO.BCM)
SW = [12, 16, 20, 21]
LED = [25, 15, 5, 4, 14]

OFF = 8
ZERO = 0
UN = 1
DEUX = 2
TROIS = 3
QUATRE = 4
CINQ = 5
SIX = 6
SEPT = 7

state = OFF 

for pin in SW:
    GPIO.setup(pin, GPIO.IN, GPIO.PUD_DOWN)

for pin in LED:
    GPIO.setup(pin, GPIO.OUT)

prevSW3 = 0
currSW3 = 0
    
try:
    while (True):
        if (state == OFF):
            GPIO.output(LED[0], GPIO.LOW)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
        elif (state == ZERO):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
        elif (state == UN):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.LOW)
        elif (state == DEUX):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
        elif (state == TROIS):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.LOW)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.LOW)
        elif (state == QUATRE):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
        elif (state == CINQ):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.LOW)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.LOW)
        elif (state == SIX):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.LOW)
            GPIO.output(LED[4], GPIO.LOW)
        elif (state == SEPT):
            GPIO.output(LED[0], GPIO.HIGH)
            GPIO.output(LED[1], GPIO.HIGH)
            GPIO.output(LED[2], GPIO.HIGH)
            GPIO.output(LED[3], GPIO.HIGH)
            GPIO.output(LED[4], GPIO.LOW)

        currSW3 = GPIO.input(SW[3])        
        
        if ((currSW3 == 0) and (prevSW3 == 1)):
            state = OFF
        
        if ((currSW3 == 1) and (prevSW3 == 0)):
            switches = GPIO.input(SW[0]) + (GPIO.input(SW[1]) * 10) + (GPIO.input(SW[2]) * 100) + (GPIO.input(SW[3]) * 1000)
            if (switches == 1000):
                state = ZERO
            elif (switches == 1001):
                state = UN
            elif (switches == 1010):
                state = DEUX
            elif (switches == 1011):
                state = TROIS
            elif (switches == 1100):
                state = QUATRE
            elif (switches == 1101):
                state = CINQ
            elif (switches == 1110):
                state = SIX
            elif (switches == 1111):
                state = SEPT

        
        prevSW3 = currSW3
        sleep(1)
        
except KeyboardInterrupt:
    GPIO.cleanup()
