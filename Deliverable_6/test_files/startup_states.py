import RPi.GPIO as GPIO
import time


dip_pins = [17, 27, 22, 23] 
led_pins = dip_pins  

# GPIO Setup
GPIO.setmode(GPIO.BCM)
GPIO.setup(dip_pins, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)  
GPIO.setup(led_pins, GPIO.OUT)  

# Mode mapping based on the provided table
mode_names = {
    0b0000: "Don't Move",
    0b1000: "Single",
    0b1001: "Multiple",
    0b1100: "Straight",
    0b1101: "Figure 8",
    0b1110: "Square",
    0b1111: "Debug",
}

def read_dip_switch():
    """Reads the 4-bit DIP switch and returns an integer (0-15)"""
    return sum((GPIO.input(dip_pins[i]) << i) for i in range(4))

def update_leds():
   
    dip_value = read_dip_switch()

    # Extract bits for LED control
    bit_0, bit_1, bit_2, bit_3 = [(dip_value >> i) & 1 for i in range(4)]

    
    GPIO.output(led_pins[0], bit_0)  # Green LED
    GPIO.output(led_pins[1], bit_1)  # Blue LED
    GPIO.output(led_pins[2], bit_2)  # Yellow LED
    GPIO.output(led_pins[3], bit_3)  # Red LED (Bit 3 - Start Indicator)

    # Print the selected mode
    mode_str = mode_names.get(dip_value, "Unknown Mode")
    print(f"Current Mode: {mode_str}")

try:
    print("Starting DIP Switch Reader... Press CTRL+C to stop.")
    while True:
        update_leds()
        time.sleep(0.2)

except KeyboardInterrupt:
    print("\nExiting program.")
    GPIO.cleanup()  
