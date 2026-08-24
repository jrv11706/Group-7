import RPi.GPIO as GPIO
from time import sleep

GPIO.setmode(GPIO.BCM)

bit_pins  = [23, 24, 25, 8]     # order is bit 0, 1, 2, 3 (big endian)
bit_state = [0, 0, 0, 0]        # holding what each bit is set to
compare = 18                    # DAC is into pos (checks DAC > VAL)

for pin in bit_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

GPIO.setup(compare, GPIO.IN, GPIO.PUD_OFF)

def approximate():
    GPIO.output(bit_pins[3], GPIO.LOW)
    GPIO.output(bit_pins[2], GPIO.LOW)
    GPIO.output(bit_pins[1], GPIO.LOW)
    GPIO.output(bit_pins[0], GPIO.LOW)
    for i in range(3, -1, -1):
        bit_state[i] = 1
        GPIO.output(bit_pins[i], GPIO.HIGH)
        sleep(0.2)
        if (GPIO.input(compare)):
            bit_state[i] = 0
            GPIO.output(bit_pins[i], GPIO.LOW)

try:
    while (True):
        approximate()
        print(bit_state[3], bit_state[2], bit_state[1], bit_state[0])
        sleep(0.5)
        print("")
except:
    GPIO.cleanup()
