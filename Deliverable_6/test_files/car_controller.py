import RPi.GPIO as GPIO
import time
from motor import Motor

class CarController:
    def __init__(self, left_motor, right_motor):
        """ Initializes the car controller with two motors. """
        self.left_motor = left_motor
        self.right_motor = right_motor

    def move_straight(self, speed=50):
        """ Moves the car forward. """
        self.left_motor.move_forward(speed)
        self.right_motor.move_forward(speed)

    def move_square(self, speed=50, duration=1):
        """ Moves the car in a square pattern. """
        for _ in range(4):
            self.move_straight(speed)
            time.sleep(duration)
            self.turn_right(50, 0.5)  # Turn right for 0.5 seconds

    def move_figure_8(self, speed=50):
        """ Moves the car in a figure 8 pattern. """
        self.left_motor.move_forward(speed)
        self.right_motor.move_forward(int(speed * 0.7))  # Adjust for turning
        time.sleep(2)
        self.left_motor.move_forward(int(speed * 0.7))
        self.right_motor.move_forward(speed)
        time.sleep(2)

    def turn_right(self, speed=50, duration=0.5):
        """ Turns the car right. """
        self.left_motor.move_forward(speed)
        self.right_motor.move_backward(speed)
        time.sleep(duration)

    def stop(self):
        """ Stops the car. """
        self.left_motor.stop()
        self.right_motor.stop()
