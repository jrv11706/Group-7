import RPi.GPIO as GPIO
import time

# Define motor pins
M2F = 6   # Motor 2 Forward (Left Wheel)
M2S = 13  # Motor 2 Speed (Enable - PWM)
M2B = 19  # Motor 2 Backward
M1F = 22  # Motor 1 Forward (Right Wheel)
M1S = 17  # Motor 1 Speed (Enable - PWM)
M1B = 27  # Motor 1 Backward

# Define Encoder Pins
ENCR = 18 # Motor 1 (Right) Encoder
ENCL = 23 # Motor 2 (Left) Encoder

# Encoder parameters
SLOTS_PER_REV = 20  # 20 slots per revolution
MEASUREMENT_INTERVAL = 0.2  # 5 checks per second (every 0.2s)

# Transfer Function Coefficients
M_r, B_r = 1.0097, 30.7287  # Right Motor: RPM_R = M_r * Duty + B_r
M_l, B_l = 1.5186, 28.4807  # Left Motor: RPM_L = M_l * Duty + B_l
TF_K, TF_B = 1.0747, 25.4778  # Transfer function: RPM_L = TF_K * RPM_R + TF_B

# PID Controller Gains (Tuned for smoother response)
Kp = 0.8   # Proportional gain (lowered to prevent oscillation)
Ki = 0.05  # Integral gain (prevents overshoot)
Kd = 0.02  # Derivative gain (reduces quick jumps)

# Initialize GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup([M1F, M1S, M1B, M2F, M2S, M2B], GPIO.OUT)
GPIO.setup([ENCR, ENCL], GPIO.IN, pull_up_down=GPIO.PUD_UP)

# Initialize PWM
pwm_M1 = GPIO.PWM(M1S, 1000)  # 1 kHz PWM frequency for Motor 1
pwm_M2 = GPIO.PWM(M2S, 1000)  # 1 kHz PWM frequency for Motor 2

# Start motors moving forward
GPIO.output(M1F, GPIO.HIGH)
GPIO.output(M1B, GPIO.LOW)
GPIO.output(M2F, GPIO.HIGH)
GPIO.output(M2B, GPIO.LOW)

# Global variables for encoder counts
encoder_count_R = 0
encoder_count_L = 0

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

# Start PWM with lower initial duty cycle
initial_duty_cycle = 40  # Start lower to keep power consumption lower
pwm_M1.start(initial_duty_cycle)
pwm_M2.start(initial_duty_cycle)

# PID control loop variables
prev_error = 0
integral = 0

try:
    while True:
        # Reset encoder counts
        encoder_count_R = 0
        encoder_count_L = 0

        # Wait for measurement interval (checking 5 times per second)
        time.sleep(MEASUREMENT_INTERVAL)

        # Compute actual RPM from encoder counts
        elapsed_time = MEASUREMENT_INTERVAL
        rpm_R = (encoder_count_R / SLOTS_PER_REV) * (60 / elapsed_time)
        rpm_L = (encoder_count_L / SLOTS_PER_REV) * (60 / elapsed_time)

        # Compute expected RPMs from the transfer functions
        expected_rpm_R = M_r * initial_duty_cycle + B_r
        expected_rpm_L = M_l * initial_duty_cycle + B_l

        # Compute expected RPM_L from transfer function
        expected_rpm_L_from_TF = TF_K * expected_rpm_R + TF_B

        # Error: Difference between expected and actual RPM
        error_L = expected_rpm_L_from_TF - rpm_L
        error_R = expected_rpm_R - rpm_R

        # PID control calculations
        integral += (error_L + error_R) * elapsed_time
        derivative = ((error_L + error_R) - prev_error) / elapsed_time
        correction = Kp * (error_L + error_R) + Ki * integral + Kd * derivative
        prev_error = error_L + error_R

        # Apply a limit to correction to prevent extreme adjustments
        correction = max(-5, min(5, correction))  # Limit correction between -5% and +5%

        # Adjust duty cycles to balance speeds, keeping them in a safe range (15-80%)
        new_duty_cycle_R = max(15, min(80, initial_duty_cycle + correction))
        new_duty_cycle_L = max(15, min(80, initial_duty_cycle - correction))

        # Apply new duty cycles
        pwm_M1.ChangeDutyCycle(new_duty_cycle_R)
        pwm_M2.ChangeDutyCycle(new_duty_cycle_L)

        # Debug output
        print(f"Expected RPM Right: {expected_rpm_R:.2f}, Actual RPM Right: {rpm_R:.2f}")
        print(f"Expected RPM Left (TF): {expected_rpm_L_from_TF:.2f}, Actual RPM Left: {rpm_L:.2f}")
        print(f"Error: {error_L:.2f}, {error_R:.2f}, Correction: {correction:.2f}")
        print(f"New Duty Cycle R: {new_duty_cycle_R:.2f}, New Duty Cycle L: {new_duty_cycle_L:.2f}\n")

except KeyboardInterrupt:
    print("Stopped by user")

finally:
    pwm_M1.stop()
    pwm_M2.stop()
    GPIO.cleanup()
