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
WHEELBASE_INCHES = 6  # Adjust based on your robot's width

TARGET_DISTANCE_INCHES = 24  # Move forward 30 inches
TURN_DISTANCE = (math.pi * WHEELBASE_INCHES) / 4  # 90-degree turn distance
TURN_PULSES = TURN_DISTANCE / DISTANCE_PER_PULSE  # Encoder pulses for a turn

MEASUREMENT_INTERVAL = 0.2  
Kp = 0.75  # Proportional control

# Initialize GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup([M1F, M1S, M1B, M2F, M2S, M2B], GPIO.OUT)
GPIO.setup([ENCR, ENCL], GPIO.IN, pull_up_down=GPIO.PUD_UP)

GPIO.output(M1F, GPIO.HIGH)
GPIO.output(M1B, GPIO.LOW)
GPIO.output(M2F, GPIO.HIGH)
GPIO.output(M2B, GPIO.LOW)

# Initialize PWM (Scaled to 100)
pwm_M1 = GPIO.PWM(M1S, 1000)  
pwm_M2 = GPIO.PWM(M2S, 1000)  

# Encoder Counts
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


GPIO.add_event_detect(ENCR, GPIO.FALLING, callback=encoder_callback_R)
GPIO.add_event_detect(ENCL, GPIO.FALLING, callback=encoder_callback_L)

# Start PWM
initial_duty_cycle = 50  
pwm_M1.start(initial_duty_cycle)
pwm_M2.start(initial_duty_cycle)

# Function to move forward
def move_forward():
    global total_distance_moved, leftPulseCount, rightPulseCount

    while total_distance_moved < TARGET_DISTANCE_INCHES:
        time.sleep(MEASUREMENT_INTERVAL)

        rpm_left = (leftPulseCount / SLOTS_PER_REV) * (60 / MEASUREMENT_INTERVAL)
        rpm_right = (rightPulseCount / SLOTS_PER_REV) * (60 / MEASUREMENT_INTERVAL)
        rpm_error = rpm_right - rpm_left  

        correction = Kp * rpm_error  
        duty_adjustment = correction * (100 / 255)  
        dutyCycleLeft = max(0, min(100, initial_duty_cycle + duty_adjustment))
        dutyCycleRight = max(0, min(100, initial_duty_cycle - duty_adjustment))

        pwm_M1.ChangeDutyCycle(dutyCycleLeft)
        pwm_M2.ChangeDutyCycle(dutyCycleRight)

        distance_moved = ((rightPulseCount + leftPulseCount) / 2) * DISTANCE_PER_PULSE
        total_distance_moved += distance_moved  

        leftPulseCount = 0
        rightPulseCount = 0

        print(f"Moving Forward - Distance: {total_distance_moved:.2f} inches")

# Function to perform a 90-degree turn
def turn_90_degrees(direction="right"):

    turn_speed = 70  
    turn_time = 1.2 

    if direction == "right":
        # Pivot Turn: Left Wheel Moves, Right Wheel Stops
        GPIO.output(M1F, GPIO.LOW)  # Stop Right Wheel
        GPIO.output(M2F, GPIO.HIGH)  # Move Left Wheel
        pwm_M1.ChangeDutyCycle(0)  # Ensure Right Motor Stops
        pwm_M2.ChangeDutyCycle(turn_speed)  # Left Motor Moves
    else:
        # Pivot Turn: Right Wheel Moves, Left Wheel Stops
        GPIO.output(M1F, GPIO.HIGH)  # Move Right Wheel
        GPIO.output(M2F, GPIO.LOW)  # Stop Left Wheel
        pwm_M1.ChangeDutyCycle(turn_speed)  # Right Motor Moves
        pwm_M2.ChangeDutyCycle(0)  # Ensure Left Motor Stops

    time.sleep(turn_time)
    pwm_M1.ChangeDutyCycle(0)
    pwm_M2.ChangeDutyCycle(0)

    time.sleep(0.5) 

  
    GPIO.output(M1F, GPIO.HIGH)  # Ensure Right Wheel Moves Forward Again
    GPIO.output(M2F, GPIO.HIGH)  # Ensure Left Wheel Moves Forward Again

    
    pwm_M1.ChangeDutyCycle(50)
    pwm_M2.ChangeDutyCycle(50)

    print( "Turn Complete!")

# Main loop to make a square
try:
    for i in range(4):  # Repeat 4 times to complete a square
        print(f"Moving Straight - Leg {i+1}/4")
        move_forward()
        time.sleep(1)
        total_distance_moved = 0  # Reset for next leg
        print(f"Turning Right - {i+1}/4")
        turn_90_degrees("right")
        time.sleep(1)

    pwm_M1.ChangeDutyCycle(0)
    pwm_M2.ChangeDutyCycle(0)
    print("Square Path Complete. Stopping Motors.")

except KeyboardInterrupt:
    print("Stopped by user")

finally:
    pwm_M1.stop()
    pwm_M2.stop()
    GPIO.cleanup()
