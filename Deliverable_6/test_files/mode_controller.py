import RPi.GPIO as GPIO
from car_controller import CarController

class ModeController:
    def __init__(self, car, dip_pins):
        """ Initializes the mode controller. """
        self.car = car
        self.dip_pins = dip_pins

        # Setup DIP switch GPIO
        for pin in self.dip_pins:
            GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    def read_dip_switch(self):
        """ Reads DIP switch settings. """
        return tuple(GPIO.input(pin) for pin in self.dip_pins)

    def get_mode(self):
        """ Determines mode based on DIP switch settings. """
        bit3, bit2, bit1, bit0 = self.read_dip_switch()

        if bit3 == 0:
            return "Don't Move"
        elif bit3 == 1 and bit2 == 1 and bit1 == 0 and bit0 == 0:
            return "Straight"
        elif bit3 == 1 and bit2 == 1 and bit1 == 0 and bit0 == 1:
            return "Figure 8"
        elif bit3 == 1 and bit2 == 1 and bit1 == 1 and bit0 == 0:
            return "Square"
        else:
            return "Unknown Mode"

    def execute_mode(self):
        """ Executes movement based on the DIP switch setting. """
        mode = self.get_mode()

        if mode == "Don't Move":
            self.car.stop()
        elif mode == "Straight":
            self.car.move_straight()
        elif mode == "Figure 8":
            self.car.move_figure_8()
        elif mode == "Square":
            self.car.move_square()
        else:
            print("Invalid mode.")
