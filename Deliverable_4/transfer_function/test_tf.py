import RPi.GPIO as GPIO
import csv
from time import perf_counter

# GPIO pin setup
motor_pin = 18
encoder_pin = 14
frequency = 1000

GPIO.setmode(GPIO.BCM)
GPIO.setup(motor_pin, GPIO.OUT, pull_up_down=GPIO.PUD_OFF)
GPIO.setup(encoder_pin, GPIO.IN, pull_up_down=GPIO.PUD_OFF)

prev_state = 0
current_state = 0
count = 0

pwm_signal = GPIO.PWM(motor_pin, frequency)

data = []

# Linear regression transfer function: y = 0.29x - 0.10
def transfer_function(duty_cycle):
    return 1.29 * duty_cycle + (-0.10)

# Measure performance of the motor
for i in range(40, 100, 1):
    
    adjusted_value = transfer_function(i)
    
    pwm_signal.start(i)  
    init_time = perf_counter()
    count = 0

    while count < 20:
        current_state = GPIO.input(encoder_pin)
        if prev_state == 0 and current_state == 1:
            count += 1
        prev_state = current_state

    pwm_signal.stop()
    end_time = perf_counter()

    timing = end_time - init_time
    data.append({
        'duty cycle': i,
        'adjusted value': adjusted_value,
        'time per revolution': timing
    })

# Save data to CSV
with open('Motor_DC_sweep.csv', 'w') as csvfile:
    fieldnames = ['duty cycle', 'adjusted value', 'time per revolution']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(data)

# Cleanup GPIO
GPIO.cleanup()
