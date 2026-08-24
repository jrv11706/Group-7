# 3 LED's and a switch
# Activity 6

from gpiozero import LED, Button
from signal import pause

# initialize GPIO pins
led1 = LED(17)
led2 = LED(27)
led3 = LED(22)

button = Button(26, bounce_time= 0.05) # bounce time is 50 ms 

# initialize the states of all the LEDS
led1.off()
led2.off()
led3.off()


led_index = 0

def switch_led():
    global led_index
    if led_index == 0:
        led1.on()
        led2.off()
        led3.off()
        led_index += 1
    elif led_index == 1:
        led1.off()
        led2.on()
        led3.off()
        led_index += 1
    else:
        led1.off()
        led2.off()
        led3.on()
        led_index = 0
    
button.when_pressed = switch_led # this is a callback function 
pause() 