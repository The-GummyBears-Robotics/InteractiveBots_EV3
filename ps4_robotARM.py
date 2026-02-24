#!/usr/bin/env pybricks-micropython

"""
Example LEGO® MINDSTORMS® EV3 Robot Arm Program
-----------------------------------------------

This program requires LEGO® EV3 MicroPython v2.0.
Download: https://education.lego.com/en-us/support/mindstorms-ev3/python-for-ev3

Building instructions can be found at:
https://education.lego.com/en-us/support/mindstorms-ev3/building-instructions#building-core
"""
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

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, TouchSensor, ColorSensor
from pybricks.parameters import Port, Stop, Direction
from pybricks.tools import wait, StopWatch
import struct

# Initialize the EV3 Brick
ev3 = EV3Brick()

# Configure the gripper motor on Port A with default settings.
gripper_motor = Motor(Port.A)

# Configure the elbow motor. It has an 8-teeth and a 40-teeth gear
# connected to it. We would like positive speed values to make the
# arm go upward. This corresponds to counterclockwise rotation
# of the motor.
elbow_motor = Motor(Port.B, Direction.COUNTERCLOCKWISE, [8, 40])

# Configure the motor that rotates the base. It has a 12-teeth and a
# 36-teeth gear connected to it. We would like positive speed values
# to make the arm go away from the Touch Sensor. This corresponds
# to counterclockwise rotation of the motor.
base_motor = Motor(Port.C, Direction.COUNTERCLOCKWISE, [12, 36])

# Limit the elbow and base accelerations. This results in
# very smooth motion. Like an industrial robot.
elbow_motor.control.limits(speed=60, acceleration=120)
base_motor.control.limits(speed=60, acceleration=120)

# Set up the Touch Sensor. It acts as an end-switch in the base
# of the robot arm. It defines the starting point of the base.
base_switch = TouchSensor(Port.S1)

# Set up the Color Sensor. This sensor detects when the elbow
# is in the starting position. This is when the sensor sees the
# white beam up close.
elbow_sensor = ColorSensor(Port.S3)

def elbow_reset():
    # Initialize the elbow. First make it go down for one second.
    # Then make it go upwards slowly (15 degrees per second) until
    # the Color Sensor detects the white beam. Then reset the motor
    # angle to make this the zero point. Finally, hold the motor
    # in place so it does not move.
    elbow_motor.run_time(-30, 1000)
    elbow_motor.run(15)
    
    while elbow_sensor.reflection() < 20:
        print(elbow_sensor.reflection())
        wait(10)
    elbow_motor.reset_angle(0)
    elbow_motor.hold()
    ev3.speaker.say("elbow motor reset")

def base_reset():
    # Initialize the base. First rotate it until the Touch Sensor
    # in the base is pressed. Reset the motor angle to make this
    # the zero point. Then hold the motor in place so it does not move.
    base_motor.run(-60)
    while not base_switch.pressed():
        wait(10)
    base_motor.reset_angle(0)
    base_motor.hold()
    ev3.speaker.say("base motor reset")

def gripper_reset():
    # Initialize the gripper. First rotate the motor until it stalls.
    # Stalling means that it cannot move any further. This position
    # corresponds to the closed position. Then rotate the motor
    # by 90 degrees such that the gripper is open.
    gripper_motor.run_until_stalled(200, then=Stop.COAST, duty_limit=50)
    gripper_motor.reset_angle(0)
    gripper_motor.run_target(200, -90)
    ev3.speaker.say("Gripper motor reset")

def object_pickup():
    # This function makes the robot lowers the elbow, closes the gripper, and
    # raises the elbow to pick up the object.

    # Lower the arm.
    elbow_motor.run_target(60, -50)
    # Close the gripper to grab the wheel stack.
    gripper_motor.run_until_stalled(200, then=Stop.HOLD, duty_limit=50)
    # Raise the arm to lift the wheel stack.
    elbow_motor.run_target(60, 0)

def object_release():
    # This function makes the robot lowers the elbow, opens the gripper to
    # release the object. Then it raises its arm again.


    # Lower the arm to put the wheel stack on the ground.
    elbow_motor.run_target(60, -50)
    # Open the gripper to release the wheel stack.
    gripper_motor.run_target(200, -90)
    # Raise the arm.
    elbow_motor.run_target(60, 0)

def reset_all ():
    elbow_reset()
    base_reset()
    gripper_reset()

    # Play three beeps to indicate that the initialization is complete.
    for i in range(3):
        ev3.speaker.beep()
        wait(100)

def auto_routine ():
    ev3.speaker.say("Autonomous operation started ")

    # This is the auto part of the program. It is a loop that repeats few times.
    #
    # First, the robot moves the object on the left towards the middle.
    # Second, the robot moves the object on the right towards the left.
    # Finally, the robot moves the object that is now in the middle, to the right.
    #
    # Now we have a wheel stack on the left and on the right as before, but they
    # have switched places. Then the loop repeats to do this over and over.
   
    # Define time limit for auto routine 
    timer_auto_limit = 6000;         
   
    # Define the three destinations for picking up and moving the wheel stacks.


    timer_auto = StopWatch();

    wait_time = 50;
    while timer_auto.time() <= timer_auto_limit:

        # Move a wheel stack from the left to the middle.
        # Rotate to the pick-up position and pickup the object
        base_motor.run_target(60, LEFT)
        object_pickup()
        wait(wait_time)
        # Rotate to the release position and release the object
        base_motor.run_target(60, MIDDLE)
        object_release()
        wait(wait_time)
        # Move a wheel stack from the right to the left.
        # Rotate to the pick-up position and pickup the object
        base_motor.run_target(60, RIGHT)
        object_pickup()
        wait(wait_time)
        # Rotate to the release position and release the object
        base_motor.run_target(60, LEFT)
        object_release()
        wait(wait_time)
        # Move a wheel stack from the middle to the right.
        # Rotate to the pick-up position and pickup the object
        base_motor.run_target(60, MIDDLE)
        object_pickup()
        wait(wait_time)
        # Rotate to the release position and release the object
        base_motor.run_target(60, RIGHT)
        object_release()
        wait(wait_time)

        wait(wait_time)
    ev3.speaker.say("Autonomous operation done ... ")

# 
LEFT = 160
MIDDLE = 100
RIGHT = 40
base_speed_factor = 0
elbow_speed_factor = 0

reset_all ()
# auto_routine ()

# PS 4 tele-operations ...

ev3.speaker.say("Tele operation started, please pick up your ps4 ")
wait(2000)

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
            gripper_motor.run_target(200, -90)
        if code == 307 and value == 1:
            print("The Triangle button was pressed")
            gripper_motor.run_until_stalled(200, then=Stop.HOLD, duty_limit=50)
    elif ev_type == 3: # Stick was moved

        # React to the left stick
        if code == 1:
            base_speed_factor = scale(value, (0,255), (1, -1))
        
        # React to the right stick
        if code == 4:
            elbow_speed_factor = scale(value, (0,255), (1, -1))

    # Set base motor speed (motion angle between LEFT and RIGHT)
 #   while base_motor.angle() < LEFT and base_motor.angle() > RIGHT:
    
    if base_motor.angle() > 165 and base_speed_factor < 0:
        wait(10)
    elif base_motor.angle() < 15 and base_speed_factor > 0:
        wait (10)
    else:
        base_motor.run(-30*base_speed_factor)

    # set elbow_motor speed (motion angle between 0 and -50)
 #   while elbow_motor.angle() < 0 and elbow_motor.angle() > -50:

    if elbow_motor.angle() > -2 and elbow_speed_factor < 0:
#        ev3.speaker.beep()
        wait(20)
    elif elbow_motor.angle() < -48 and elbow_speed_factor > 0:
#        ev3.speaker.beep()
        wait(20)
    else:
        elbow_motor.run(-30*elbow_speed_factor)


    # Read the next event
    event = in_file.read(EVENT_SIZE)

in_file.close()