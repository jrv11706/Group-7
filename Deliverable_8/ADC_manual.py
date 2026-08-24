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

try:
    while (True):
            user_in = input("Enter bit: ")
            GPIO.output(bit_pins[3], int(user_in[0]))
            GPIO.output(bit_pins[2], int(user_in[1]))
            GPIO.output(bit_pins[1], int(user_in[2]))
            GPIO.output(bit_pins[0], int(user_in[3]))

except:
    GPIO.cleanup()
