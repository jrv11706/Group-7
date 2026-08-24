import RPi.GPIO as GPIO
from time import sleep

M1F = 6
M1S = 13
M1B = 19
M2F = 22
M2S = 17
M2B = 27

GPIO.setmode(GPIO.BCM)
GPIO.setup(M1F, GPIO.OUT, pull_up_down=GPIO.PUD_OFF)
GPIO.setup(M1S, GPIO.OUT, pull_up_down=GPIO.PUD_OFF)
GPIO.setup(M1B, GPIO.OUT, pull_up_down=GPIO.PUD_OFF)
GPIO.setup(M2F, GPIO.OUT, pull_up_down=GPIO.PUD_OFF)
GPIO.setup(M2S, GPIO.OUT, pull_up_down=GPIO.PUD_OFF)
GPIO.setup(M2B, GPIO.OUT, pull_up_down=GPIO.PUD_OFF)

GPIO.output(M1S, GPIO.HIGH)
GPIO.output(M1F, GPIO.HIGH)
GPIO.output(M2S, GPIO.HIGH)
GPIO.output(M2F, GPIO.HIGH)

sleep(1)

GPIO.output(M1S, GPIO.LOW)
GPIO.output(M1F, GPIO.LOW)
GPIO.output(M2S, GPIO.LOW)
GPIO.output(M2F, GPIO.LOW)

GPIO.cleanup()