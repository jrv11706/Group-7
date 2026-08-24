# Deliverable 3 
'''
This script makes an LED blink when the input signal is read High 

initialize pin GPIO 14 to read state of the switch (either HIGH or LOW) 
initialize pin GPIO 18 to write LED HIGH or LED LOW 

'''
'''
# Import Libraries to set pins
from gpiozero import LED, Button
from signal import pause

# initialize GPIO pins
led = LED(18)
button = Button(8)

#button.when_pressed = led.on
#button.when_released = led.off

# initialize the states of all the LEDS
led.off()
# 
try:
  while True:
        if button == True: 
            button.when_pressed = led.on
            button.when_released = led.off

        else: 
            led.off
        pause()
except KeyboardInterrupt:
    led.off()
    exit()


'''

### Try RPI_GPIO library 
'''
import RPi.GPIO as GPIO

GPIO.setmode(GPIO.BCM)
GPIO.setup(23, GPIO.OUT) 	# 1_2 EN
GPIO.setup(24, GPIO.OUT) 	# 1A
GPIO.setup(25, GPIO.OUT) 	# 2A

GPIO.output(23, GPIO.HIGH)	# Enable pin always HIGH

GPIO.output(24, GPIO.LOW)	# CW: HIGH | CCW: LOW
GPIO.output(25, GPIO.HIGH)	# CW: LOW  | CCW: HIGH

try:						# Safe exiting with Ctrl+C
    while (True):
        pass
except KeyboardInterrupt:
    GPIO.cleanup()
'''


import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM) 
GPIO.setup(18, GPIO.OUT) # GPIO 18 is LED
GPIO.setup(14, GPIO.IN)  # GPIO 14 is switch



GPIO.input(14) 
GPIO.output(18, GPIO.LOW)


try: 
    while (True): 

# wait for up to 5 seconds for a rising edge (timeout is in milliseconds)
        channel = GPIO.wait_for_edge(14, GPIO.BOTH  , timeout=10000)
        if channel is None:
            #print('Timeout occurred')
            time.sleep(0.7)
        else:
            if(GPIO.input(14)):
                GPIO.output(18, GPIO.HIGH)
            else:
                GPIO.output(18, GPIO.LOW)
            #print('Edge detected on channel', 18)
            #print(channel) 
except KeyboardInterrupt:
    GPIO.cleanup()
    exit()



'''
if GPIO.input(channel):
    print('Input was HIGH')
else:
    print('Input was LOW')
'''

