#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import (Motor, InfraredSensor)
from pybricks.parameters import Port, Stop, Direction, Button, Color
from pybricks.tools import wait, StopWatch, DataLog
from pybricks.robotics import DriveBase
from pybricks.experimental import run_parallel

import struct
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
# This program uses the two PS4 sticks to control two EV3 Large Servo Motors using tank like controls

# Create the EV3 Brick
ev3 = EV3Brick()

# Create your objects here.
left_drive_motor = Motor(Port.B)
right_drive_motor = Motor(Port.C)

# Initialize the drive base.
my_robot = DriveBase(left_drive_motor, right_drive_motor, wheel_diameter=55.5, axle_track=104)
# my_robot.drive(100, 20)

left_action_motor=Motor(Port.A)
right_action_motor=Motor(Port.D)

left_drive_speed = 0
right_drive_speed = 0

# Locat the event file you want to react to, on my setup the PS4 controller button events
# are located in /dev/input/event4
infile_path = "/dev/input/event4"
in_file = open(infile_path, "rb")

# Define the format the event data will be read
# See https://docs.python.org/3/library/struct.html#format-characters for more details
FORMAT = 'llHHi'
EVENT_SIZE = struct.calcsize(FORMAT)
event = in_file.read(EVENT_SIZE)

# A helper function for converting stick values (0 to 255) to more usable numbers (-100 to 100)
def scale(val, src, dst):
    return (float(val - src[0]) / (src[1] - src[0])) * (dst[1] - dst[0]) + dst[0]

scaleFactor = 0.4

# Create a loop to react to events
while event:

    # Place event data into variables
    (tv_sec, tv_usec, ev_type, code, value) = struct.unpack(FORMAT, event)

    # If a button was pressed or released
    if ev_type == 1:

        # React to the X button
        if code == 304 and value == 0:
            print("The X button was released")
        if code == 304 and value == 1:
            print("The X button was pressed")
           #right_action_motor.run_until_stalled(speed=200, duty_limit=40)
            #right_action_motor.run_time(speed=200, time=300)
        if code == 307 and value == 1:
            print("The Triangle button was pressed")
            #right_action_motor.run_time(speed=-200,time=300)
          #right_action_motor.run_until_stalled(speed=-200, duty_limit=60)
            
        # React to the Left buttons
        if code == 310 and value == 1:
            print("Left L1 being pressed")
            scaleFactor = 0.2
        elif code == 312 and value == 1:
            print("Left L2 being pressed")
            scaleFactor = 0.8
        else:
            scaleFactor = 0.4

        # React to the R2 button
        if code == 313 and value == 1:
            scaleFactor = 0.2
        else:
            scaleFactor = 0.4
            
        # React to the Right two buttons (R1 & R2)
        if code == 311 and value == 1:
            print("Right R1 button was pressed")
            right_action_motor.run_time(speed=200, time=300)
        elif code == 313 and value == 1:
            print("Right R2 button was pressed")
            right_action_motor.run_time(speed=-200,time=300)

    elif ev_type == 3: # Stick was moved (code = 0, 1 --> left joystick x/y axis, code = 3, 4 right joystick x/y axis)
        # single stick control : 0 or 3 --> x axis, 1 or 4 --> y axis,

        # React to the left stick y axis (code =1)
        if code == 1:
            left_drive_speed = scale(value, (0,255), (100, -100))
        
        # React to the right stick y axis (code = 4)
        if code == 4:
            right_drive_speed = scale(value, (0,255), (100, -100))

    # Set motor speed
    left_drive_motor.dc(-left_drive_speed*scaleFactor)
    right_drive_motor.dc(-right_drive_speed*scaleFactor)
    
    # Read the next event
    event = in_file.read(EVENT_SIZE)

in_file.close()


   #while event:
    #(tv_sec, tv_usec, ev_type, code, value) = struct.unpack(FORMAT, event)
    #if ev_type == 3 and code == 3:
    #    right_stick_x = value
    #if ev_type == 3 and code == 4:
    #    right_stick_y = value

    # Scale stick positions to -100,100
    #forward = scale(right_stick_y, (0,255), (100,-100))
    #left = scale(right_stick_x, (0,255), (100,-100))

    # Set motor voltages. If we're steering left, the left motor
    # must run backwards so it has a -left component
    # It has a forward component for going forward too. 
    #left_motor.dc(forward - left)
    #right_motor.dc(forward + left)