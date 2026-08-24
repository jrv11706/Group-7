# GPIO2 deliverable documentation 

'''
Part 1: GPIO to PHP
Requirements: Draw a circuit diagram of GPIO2 on the PHP. Explain how it works.

GPIO pins can output low voltage DC signals. All GPIO pins are logic level and are 3.3V DC. GPIO2 is pin3 on the RP4 Pinout diagram. GPIO2 is pin3 on the RP4 Pinout diagram and is primarily used for SDA (Serial Data - for sending data). It can also be used as a pin for I2C communication.  GPIO2 works with GPIO3 - SCL (Serial Data Clock - for clocking sent data).  

GPIO2 has a default state of Pulled High. I2C requirements need a stronger pull up resistor (1.8 kOhm resistor) than other GPIO pins (50 kOhm resistor). The Pulled High state is required for I2C communication functionality.

According to the Github documentation on the PHP (Pi Hat Protector) a diode is presented on the circuit diagram. 

Circuit Analysis: Diode Analysis
Anode = 0 V
Cathode = 3.3 V
V+ - V- >= 0 

0 DC - 3.3V = -3.3V DC
The diode will be reversed polarity assuming an ideal diode model and therefore D2 is normally off. 

After reviewing the Github Documentation on the Diode in the PHP. We learned that the diode is a MM1z3v3 Zener Diode. This is a 3.3 V DC Zener Diode with low power dissipation (500 mW) with a reverse breakdown current of 5 uA.

Zener Diodes operate in reverse bias and the diode used in the PHP will conduct, allowing current to flow in the reverse direction. This serves as a Voltage Regulation allowing the GPIO2 pin to maintain or clamp the output to 3.3 V DC. This is required as GPIO pins output a digital high or digital low.

The 200 ohm resistor between GPIO2 on the RP4 and GPIO2* on the Pi Hat Protector serves to mitigate voltage spikes between both components. 

Key Design Decision(s)
What did your team clarify about the design?  
The PHP documentation on the Github Deliverable showed a diode being used as protection from AC signals backfeeding into the RP4. The diode used in the image looked like a normal diode. The part number given was mm1z3v3. After looking up the diode’s datasheet, we noticed that this is an 3.3 V DC low power dissipation 500 mW Zener Diode with a reverse current of 5 uA. 

What were the competing choices in the design?
Design of the PHP was not required. 
A possible competing choice was to not use the PHP and just plug into the RP4 GPIO2 pins or use a different Pi Hat such as a motor shield. 

Ultimately what did your team choose and why?  
Course requirements dictate that we must use the PHP.  


TEST… Test… test
What aspects of the design need to be tested? 
Software? 
We could perform a software simulation to test the functionality. The output should be 3.3V DC and see what happens when a 1.0 V AC signal is passed as input instead. 

Hardware? 
We could verify the software simulation by plugging in the PHP into the RP4 and attaching the GPIO breakout cable from GPIO2* to a breadboard. Then we can directly measure the voltage output using a multimeter. 

Who is responsible for testing?
Testing is the best way to identify a misunderstanding at an early stage in development. Ultimately testing is a methodical approach that ensures the next logical step is attainable. We are all responsible for understanding each underlying step and therefore responsible for testing. In a group dynamic, testing is the responsibility of the person or person’s working on the deliverable. The team’s ability to communicate ensures everyone’s understanding.  
Tests ran?
Online simulation using LTSpice was conducted. 
Simulation Image

Conclusions from testing?   
Testing using Simulation software revealed a 3.3 V DC as output of PHP at the GPIO2* going into the system.
3.3 V DC from the input of RP4 from GPIO2 passes through the PHP and remains 3.3 V DC as output. 


In summary, GPIO2 is a 3.3 V DC using SDA to send data via digital ones and zeros. Its pull up resistor has a default PULL HIGH state. GPIO2 works with GPIO3 (SCL). GPIO2 has an alternative function that can use I2C (communication protocol). 

The PHP on the RP4 has a zener diode that acts a voltage regulator to clamp the output at GPIO2* at 3.3 V DC. The output from GPIO2 on the RP4 equals the output of GPIO2* with added stability to the signal and the PHP ensures reliability to digital outputs. The PHP also provides protection from accidental shorting by raising the pins and allowing better accessibility. The 200 ohm resistor in the PHP serves to mitigate voltage spikes.


'''