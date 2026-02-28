#!/usr/bin/env pybricks-micropython
import struct

from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.hubs import EV3Brick
from pybricks.parameters import Button, Color, Direction, Port, Stop
from pybricks.tools import DataLog, StopWatch, wait

# This program uses the two PS4 sticks to control two EV3 Large Servo Motors using tank like controls
'''
Key mapping as shown below
Type = 1, code & possible value
L1 - 310 (0,1)
L2 - 312 (0,1)
L3 - 317 (0,1)
R1 - 311 (0,1)
R2 - 313 (0,1)
R3 - 318 (0,1)
Triangle - 307 (0,1)
Square - 308 (0,1)
Cross - 304 (0,1)
Circle - 305 (0,1)
Share - 314 (0,1)
Option - 315 (0,1)
PS - 316 (0,1)
Type = 3, code & possible value
Left Stick Y - 1 (Up 0 - Down 255)
Left Stick X - 0 (Left 0 - Right 255)
Right Stick Y - 4 (Up 0 - Down 255)
Right Stick X - 3 (Left 0 - Right 255)
L2 - 2 (0 - 255)
R2 - 5 (0 - 255)
dpad Up & Down - 17 (-1, 0, 1)
dpad Left & Right- 16 (-1, 0, 1)
'''
# Create your objects here.
ev3 = EV3Brick()
left_motor = Motor(Port.B)
right_motor = Motor(Port.C)
right_drive_speed =0
left_drive_speed =0
infrared_sensor = InfraredSensor(Port.S4)

# Locat the event file you want to react to, on my setup the PS4 controller button events
# are located in /dev/input/event4
infile_path = "/dev/input/event4"
in_file = open(infile_path, "rb")
speedlevel = 0.75
# Define the format the event data will be read
# See https://docs.python.org/3/library/struct.html#format-characters for more details
FORMAT = 'llHHi'
EVENT_SIZE = struct.calcsize(FORMAT)
event = in_file.read(EVENT_SIZE)

# A helper function for converting stick values (0 to 255) to more usable numbers (-100 to 100)
def scale(val, src, dst):
    return (float(val - src[0]) / (src[1] - src[0])) * (dst[1] - dst[0]) + dst[0]

# Create a loop to react to events
# This loop react to all main PS4 button and sstick events. I ave left out buttons like
# share and options, but can easily be added in by referring to the table on the 
# GitHub page: https://github.com/codeadamca/python-connect-ps4
while event:

    # Place event data into variables
    (tv_sec, tv_usec, ev_type, code, value) = struct.unpack(FORMAT, event)
    
    # If a button was pressed or released
    # if ev_type == 1:

    #     # React to the X button
    if code == 304 and value == 0:
        print("The X button was released")
    elif code == 304 and value == 1:
        print("The X button was pressed")
        if infrared_sensor.distance() < 20:
            for i in range(5):
                ev3.light.on(Color.RED)
                wait(100)
                ev3.light.on(Color.GREEN)
                wait(100)
                print(infrared_sensor.distance)
            ev3.speaker.say("Hello, How are you? Do you like robots ?")

    #     # React to the Circle button
    #     elif code == 305 and value == 0:
    #         print("The Circle button was released")
    #     elif code == 305 and value == 1:
    #         print("The Circle button was pressed")

    #     # React to the Triangle button
    #     elif code == 307 and value == 0:
    #         print("The Triangle button was released")
    #     elif code == 307 and value == 1:
    #         print("The Triangle button was pressed")

    #     # React to the Square button
    #     elif code == 308 and value == 0:
    #         print("The Square button was released")
    #     elif code == 308 and value == 1:
    #         print("The Square button was pressed")

    # React to the L1 button
    if code == 310 and value == 0:
        speedlevel = 0.75
      
    elif code == 310 and value == 1:
        speedlevel = 1
       
    # React to the R1 & L1 buttons
    if code == 311 and value == 0:
        speedlevel = 0.75
       
    elif code == 311 and value == 1:
        speedlevel =0.5
     
    if code == 1:
            left_drive_speed = scale(value, (0,255), (100, -100))
            print(code, left_drive_speed)
    if code == 4:
            right_drive_speed = scale(value, (0,255), (100, -100))
            print(code, right_drive_speed)
            
            
    left_motor.dc(-left_drive_speed*speedlevel)
    right_motor.dc(-right_drive_speed*speedlevel)
    # Set motor speed

    # Read the next event
    event = in_file.read(EVENT_SIZE)

in_file.close()