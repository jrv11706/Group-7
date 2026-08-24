import RPi.GPIO as GPIO

#===Pin Assignment===#
#====================#
motor1_pin = 18      #
motor2_pin = 19      #
#====================#

#===============GPIO Setup===============#
#========================================#
GPIO.setmode(GPIO.BCM)                   # Sets the Pin numbering to the GPIO #
GPIO.setup(motor1_pin, GPIO.OUT,         # Sets the motor pin as an output
            pull_up_down=GPIO.PUD_OFF)   # 
GPIO.setup(motor2_pin, GPIO.OUT,         # Sets the motor pin as an output
            pull_up_down=GPIO.PUD_OFF)   # 
motor1_pwm = GPIO.PWM(motor1_pin, 1000)  # Sets up the PWM signal (1000 Hz for signal freq)
motor2_pwm = GPIO.PWM(motor2_pin, 1000)  # Sets up the PWM signal (1000 Hz for signal freq)
#========================================#

motor1_pwm.start(69)    # Slow motor
motor2_pwm.start(66)    # Fast motor

try:
    while (True):
        pass
except KeyboardInterrupt:
    motor1_pwm.stop()
    motor2_pwm.stop()
    GPIO.cleanup()