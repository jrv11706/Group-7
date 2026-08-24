'''
This script makes an LED blink when the input signal is read High 

initialize pin GPIO 23 to read state of the switch (either HIGH or LOW) 
initialize pin GPIO 18 to write LED HIGH or LED LOW 

'''

import RPi.GPIO as GPIO
import time

switch = 14
led = 18

GPIO.setmode(GPIO.BCM) 
GPIO.setup(18, GPIO.OUT) # GPIO 18 is LED
GPIO.setup(14, GPIO.IN)  # GPIO 14 is switch



GPIO.input(14) 
GPIO.output(18, GPIO.LOW)

state=GPIO.input(14)

'''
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
                print("ahhh")
            else:
                GPIO.output(led, GPIO.LOW)
            #print('Edge detected on channel', led)
            #print(channel) 
except KeyboardInterrupt:
    GPIO.cleanup()
    exit()
'''

# This code can be used to demonstrate a hardware debouncing method.
# (Will be working very quick and checking every system clock lol)
try:
    while (True):
        
        if (GPIO.input(switch)):
            GPIO.output(led, GPIO.HIGH)
            print("Switch is HIGH and LED is on")
        else:
            GPIO.output(led, GPIO.LOW)
            print("Switch is LOW and LED is off")
        

except KeyboardInterrupt:
    GPIO.cleanup()
    exit()
