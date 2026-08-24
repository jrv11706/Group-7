import RPi.GPIO as GPIO
import time

class Motor:
    def __init__(self, signal, forward, backward, encoder):
        self.signal_pin = signal
        self.forward_pin = forward
        self.backward_pin = backward
        self.encoder_pin = encoder
        self.pwm = None

        
        GPIO.setup(self.signal_pin, GPIO.OUT)
        GPIO.setup(self.forward_pin, GPIO.OUT)
        GPIO.setup(self.backward_pin, GPIO.OUT)
        GPIO.setup(self.encoder_pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

        GPIO.output(self.forward_pin, GPIO.LOW)
        GPIO.output(self.backward_pin, GPIO.LOW)

        
        self.pwm = GPIO.PWM(self.signal_pin, 1000)  
        self.pwm.start(0)  

    def set_speed(self, speed):
        """ Sets the motor speed (0-100). """
        self.pwm.ChangeDutyCycle(speed)

    def move_forward(self, speed=50):
        """ Moves the motor forward. """
        GPIO.output(self.forward_pin, GPIO.HIGH)
        GPIO.output(self.backward_pin, GPIO.LOW)
        self.set_speed(speed)

    def move_backward(self, speed=50):
        """ Moves the motor backward. """
        GPIO.output(self.forward_pin, GPIO.LOW)
        GPIO.output(self.backward_pin, GPIO.HIGH)
        self.set_speed(speed)

    def stop(self):
        """ Stops the motor. """
        GPIO.output(self.forward_pin, GPIO.LOW)
        GPIO.output(self.backward_pin, GPIO.LOW)
        self.set_speed(0)

    def cleanup(self):
        """ Cleans up GPIO resources. """
        self.pwm.stop()
        GPIO.cleanup()
