from time import perf_counter

class Encoder:
    def __init__(self, encoder_pin):
        """ Initializes encoder with given GPIO pin. """
        self.encoder_pin = encoder_pin
        self.enc_counter = 0
        self.start_time = perf_counter()
        self.end_time = 0
        self.wheel_time = 0

    def wheel_callback(self, channel):
        """ Callback function triggered on encoder pulse. """
        self.enc_counter += 1
        if self.enc_counter == 5:
            self.end_time = perf_counter()
            self.wheel_time = self.end_time - self.start_time
            self.start_time = perf_counter()
            self.enc_counter = 0
