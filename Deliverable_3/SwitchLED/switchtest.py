import RPi.GPIO as GPIO
import time

# Pin configuration
switch = 14  # GPIO 14 for the switch
led = 18     # GPIO 18 for the LED

# GPIO setup
GPIO.setmode(GPIO.BCM)
GPIO.setup(led, GPIO.OUT)  # GPIO 18 is LED
GPIO.setup(switch, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)  # GPIO 14 is switch with pull-down resistor

# Variables for debouncing
debounce_time = 0.05  # 50 milliseconds debounce time
last_state = GPIO.LOW
last_time = time.time()

try:
    while True:
        # Read the current state of the switch
        current_state = GPIO.input(switch)
        current_time = time.time()

        # Check if the state has changed and if the debounce time has passed
        if current_state != last_state and (current_time - last_time) > debounce_time:
            last_state = current_state  # Update the last state
            last_time = current_time    # Update the last time

            # Turn LED on/off based on switch state
            if current_state == GPIO.HIGH:
                GPIO.output(led, GPIO.HIGH)
            else:
                GPIO.output(led, GPIO.LOW)

except KeyboardInterrupt:
    GPIO.cleanup()
    exit()
