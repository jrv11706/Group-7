import RPi.GPIO as GPIO
from time import perf_counter
GPIO.setmode(GPIO.BCM)

class motor:
    # Internal variables #
    SignalPin   = 0
    ForwardPin  = 0
    BackwardPin = 0
    EncoderPin  = 0

    wheel_time = 0
    encCounter = 0
    end_time = 0
    start_time = 0

    def __init__(self, Signal:int, Forward:int, Backward:int, Encoder:int):
        # Define the pin numbers to use #
        self.SignalPin = Signal
        self.ForwardPin = Forward
        self.BackwardPin = Backward
        self.EncoderPin = Encoder

        # Setup each pin for use #
        GPIO.setup(self.SignalPin, GPIO.OUTPUT, pull_up_down=GPIO.PUD_OFF)
        GPIO.output(self.SignalPin, GPIO.LOW)
        GPIO.setup(self.ForwardPin, GPIO.OUTPUT, pull_up_down=GPIO.PUD_OFF)
        GPIO.output(self.ForwardPin, GPIO.LOW)
        GPIO.setup(self.BackwardPin, GPIO.OUTPUT, pull_up_down=GPIO.PUD_OFF)
        GPIO.output(self.BackwardPin, GPIO.LOW)
        GPIO.setup(self.EncoderPin, GPIO.INPUT, pull_up_down=GPIO.PUD_OFF)

    def wheel_callback(self):
        self.encCounter += 1
        if (self.encCounter == 5):
            self.end_time = perf_counter()
            self.encCounter = 0
            self.start_time = perf_counter()
            self.wheel_time = self.start_time - self.end_time