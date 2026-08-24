import pigpio
import time

# Initialize pigpio
pi = pigpio.pi()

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

# Set up motor control pins as outputs
motor_pins = [M1F, M1S, M1B, M2F, M2S, M2B]
for pin in motor_pins:
    pi.set_mode(pin, pigpio.OUTPUT)

# Set up encoder pins as inputs with pull-up resistors
encoder_pins = [ENCR, ENCL]
for pin in encoder_pins:
    pi.set_mode(pin, pigpio.INPUT)
    pi.set_pull_up_down(pin, pigpio.PUD_UP)

def set_motor_speed(pin, duty_cycle):
  pwm_value = int((duty_cycle/100)*255) #i still want to use the 0-100 scale ngl
  pi.set_PWM_frequency(pin,15)
  pi.set_PWM_dutycycle(pin, pwm_value)

def move_forward(speed):
  pi.write(M1F, 1)
  pi.write(M1B, 0)
  pi.write(M2F, 1)
  pi.write(M2B, 0)
  set_motor_speed(M1S, speed)
  set_motor_speed(M2S, speed)

def turn_right(speed):
  pi.write(M1F, 0)
  pi.write(M1B, 0)
  pi.write(M2F, 1)
  pi.write(M2B, 0)
  set_motor_speed(M1S, 0)
  set_motor_speed(M2S, speed)

def stop_motors():
  pi.write(M1F, 0)
  pi.write(M1B, 0)
  pi.write(M2F, 0)
  pi.write(M2B, 0)
  pi.set_PWM_dutycycle(M1S, 0)
  pi.set_PWM_dutycycle(M2S, 0)

for _ in range(4):
  time.sleep(1)
  move_forward(68)
  time.sleep(1.5)
  stop_motors()
  time.sleep(0.5)

  turn_right(68)  
  time.sleep(1)  
  stop_motors()
  time.sleep(0.5)  


pi.stop()

