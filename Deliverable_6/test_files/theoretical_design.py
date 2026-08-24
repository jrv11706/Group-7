import RPi.GPIO as GPIO
import time
import math

# Define motor pins
M2F = 6   # Motor 2 Forward (Left Wheel)
M2S = 13  # Motor 2 Speed (Enable - PWM)
M2B = 19  # Motor 2 Backward
M1F = 22  # Motor 1 Forward (Right Wheel)
M1S = 17  # Motor 1 Speed (Enable - PWM)
M1B = 27  # Motor 1 Backward

# Define Encoder Pins
ENCR = 18  # Motor 1 (Right) Encoder
ENCL = 23  # Motor 2 (Left) Encoder

# Encoder and Distance Parameters
SLOTS_PER_REV = 20  
WHEEL_DIAMETER_INCHES = 68 * 0.03937  
WHEEL_CIRCUMFERENCE = math.pi * WHEEL_DIAMETER_INCHES  
DISTANCE_PER_PULSE = WHEEL_CIRCUMFERENCE / SLOTS_PER_REV  

MEASUREMENT_INTERVAL = 0.2  
Kp = 0.75  # P-Control constant

# Initialize GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup([M1F, M1S, M1B, M2F, M2S, M2B], GPIO.OUT)
GPIO.setup([ENCR, ENCL], GPIO.IN, pull_up_down=GPIO.PUD_UP)

# Initialize PWM (Scaled to 100)
pwm_M1 = GPIO.PWM(M1S, 1000)  
pwm_M2 = GPIO.PWM(M2S, 1000)  

# Global variables for encoder counts
leftPulseCount = 0
rightPulseCount = 0
total_distance_moved = 0.0  

# Encoder callback functions
def encoder_callback_R(channel):
    global rightPulseCount
    rightPulseCount += 1

def encoder_callback_L(channel):
    global leftPulseCount
    leftPulseCount += 1

# Attach interrupts
GPIO.add_event_detect(ENCR, GPIO.FALLING, callback=encoder_callback_R)
GPIO.add_event_detect(ENCL, GPIO.FALLING, callback=encoder_callback_L)

def auto_correct_speed():
    """Function to correct motor speed based on encoder readings."""
    global leftPulseCount, rightPulseCount, total_distance_moved

    # Compute RPM from encoder pulses
    rpm_left = (leftPulseCount / SLOTS_PER_REV) * (60 / MEASUREMENT_INTERVAL)
    rpm_right = (rightPulseCount / SLOTS_PER_REV) * (60 / MEASUREMENT_INTERVAL)

    # Compute RPM error and correction
    rpm_error = rpm_left - rpm_right
    correction = Kp * rpm_error

    # Scale correction to PWM
    duty_adjustment = correction * (100 / 255)  
    dutyCycleLeft = max(0, min(100, initial_duty_cycle + duty_adjustment))
    dutyCycleRight = max(0, min(100, initial_duty_cycle - duty_adjustment))

    # Apply corrected duty cycles
    pwm_M1.ChangeDutyCycle(dutyCycleLeft)
    pwm_M2.ChangeDutyCycle(dutyCycleRight)

    # Update total distance moved
    distance_moved = ((rightPulseCount + leftPulseCount) / 2) * DISTANCE_PER_PULSE
    total_distance_moved += distance_moved  

    # Reset encoder counts after distance calculation
    leftPulseCount = 0
    rightPulseCount = 0

    # Debug Output
    print(f"Distance: {total_distance_moved:.2f} inches")
    print(f"Left RPM: {rpm_left:.2f}, Right RPM: {rpm_right:.2f}")
    print(f"RPM Error: {rpm_error:.2f}, Correction: {correction:.2f}")
    print(f"Duty Cycle Left: {dutyCycleLeft:.2f}, Duty Cycle Right: {dutyCycleRight:.2f}\n")

def drive_straight(target_distance_inches):
    """Drives the car straight for a given distance in inches while using auto-correction."""
    global total_distance_moved
    total_distance_moved = 0.0  # Reset total distance moved

    # Start Motors
    GPIO.output(M1F, GPIO.HIGH)
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2F, GPIO.HIGH)
    GPIO.output(M2B, GPIO.LOW)

    pwm_M1.start(initial_duty_cycle)
    pwm_M2.start(initial_duty_cycle)

    try:
        while total_distance_moved < target_distance_inches:
            time.sleep(MEASUREMENT_INTERVAL)
            auto_correct_speed()  # Call correction function

        # Stop motors after reaching target distance
        pwm_M1.ChangeDutyCycle(0)
        pwm_M2.ChangeDutyCycle(0)
        print("Target distance reached. Stopping motors.")

    except KeyboardInterrupt:
        print("Stopped by user")

    finally:
        pwm_M1.stop()
        pwm_M2.stop()
        GPIO.cleanup()

def turn_right_90():
    print("Turning right 90 degrees...")

    GPIO.output(M1F, GPIO.LOW)  # Stop right motor
    GPIO.output(M1B, GPIO.LOW)
    GPIO.output(M2F, GPIO.HIGH)  # Move left motor
    GPIO.output(M2B, GPIO.LOW)

    pwm_M2.start(initial_duty_cycle + 20)  # Increase left motor speed slightly

    time.sleep(1.2) 

    pwm_M2.ChangeDutyCycle(0)  # Stop left motor
    print("Turn completed.")

def move_in_square(side_length_inches):
    
    for _ in range(4):
        drive_straight(side_length_inches)  # Move forward
        time.sleep(0.5)  # Small delay before turning
        turn_right_90()  # Turn 90 degrees right
        time.sleep(0.5)  # Small delay before moving again


# Set initial duty cycle
initial_duty_cycle = 50  

# Run the function to drive straight for 3 feet (36 inches)
drive_straight(36)
