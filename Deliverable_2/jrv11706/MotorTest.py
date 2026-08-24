import RPi.GPIO as GPIO

GPIO.setmode(GPIO.BCM)
GPIO.setup(23, GPIO.OUT) 	# 1_2 EN
GPIO.setup(24, GPIO.OUT) 	# 1A
GPIO.setup(25, GPIO.OUT) 	# 2A

GPIO.output(23, GPIO.HIGH)	# Enable pin always HIGH

GPIO.output(24, GPIO.LOW)	# CW: HIGH | CCW: LOW
GPIO.output(25, GPIO.HIGH)	# CW: LOW  | CCW: HIGH

try:						# Safe exiting with Ctrl+C
    while (True):
        pass
except KeyboardInterrupt:
    GPIO.cleanup()