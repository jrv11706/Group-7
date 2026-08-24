import RPi.GPIO as GPIO
import time
import csv
from time import perf_counter

# Define motor pins
M2F = 6   # Motor 2 Forward (Left Wheel)
M2S = 26  # Motor 2 Speed (Enable - PWM)
M2B = 19  # Motor 2 Backward
M1F = 22  # Motor 1 Forward (Right Wheel)
M1S = 17  # Motor 1 Speed (Enable - PWM)
M1B = 27  # Motor 1 Backward

# Define Encoder Pins
ENCR = 18 # Motor 1 (Right) Encoder
ENCL = 23 # Motor 2 (Left) Encoder

# Encoder parameters
SLOTS_PER_REV = 20  # 20 slots per revolution
MEASUREMENT_INTERVAL = 1.0  # Time in seconds for RPM measurement

# Initialize GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup([M1F, M1S, M1B, M2F, M2S, M2B], GPIO.OUT)
GPIO.setup([ENCR, ENCL], GPIO.IN, pull_up_down=GPIO.PUD_UP)

# Initialize PWM
pwm_M1 = GPIO.PWM(M1S, 1000)  # 1 kHz PWM frequency
pwm_M2 = GPIO.PWM(M2S, 1000)

# Initialize forward motion
GPIO.output(M1F, GPIO.HIGH)
GPIO.output(M1B, GPIO.LOW)
GPIO.output(M2F, GPIO.HIGH)
GPIO.output(M2B, GPIO.LOW)

# Global variables for encoder counts
encoder_count_R = 0
encoder_count_L = 0
start_time = 0

# Encoder callback functions
def encoder_callback_R(channel):
    global encoder_count_R
    encoder_count_R += 1

def encoder_callback_L(channel):
    global encoder_count_L
    encoder_count_L += 1

# Attach interrupts
GPIO.add_event_detect(ENCR, GPIO.FALLING, callback=encoder_callback_R)
GPIO.add_event_detect(ENCL, GPIO.FALLING, callback=encoder_callback_L)

# Start PWM
pwm_M1.start(0)
pwm_M2.start(0)

# Open CSV file to save data
csv_filename = "motor_performance.csv"
try:
    with open(csv_filename, mode="w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Duty Cycle", "RPM Right", "RPM Left"])  # Write header row

        # Iterate duty cycle from 20 to 255
        for duty_cycle in range(0,100, 2):  # Increase in steps of 5
            pwm_M1.ChangeDutyCycle(duty_cycle)
            pwm_M2.ChangeDutyCycle(duty_cycle)

            # Reset encoder counts
            encoder_count_R = 0
            encoder_count_L = 0

            # Start timing
            start_time = time.time()
            time.sleep(MEASUREMENT_INTERVAL)  # Measure for defined interval
            elapsed_time = time.time() - start_time

            # Calculate RPM
            rpm_R = (encoder_count_R / SLOTS_PER_REV) * (60 / elapsed_time)
            rpm_L = (encoder_count_L / SLOTS_PER_REV) * (60 / elapsed_time)

            print(f"Duty Cycle: {duty_cycle} | RPM Right: {rpm_R:.2f} | RPM Left: {rpm_L:.2f}")

            # Write data to CSV
            writer.writerow([duty_cycle, rpm_R, rpm_L])

    print(f"Data saved to {csv_filename}")

except KeyboardInterrupt:
    print("Interrupted by user")

finally:
    # Cleanup
    pwm_M1.stop()
    pwm_M2.stop()
    GPIO.cleanup()
