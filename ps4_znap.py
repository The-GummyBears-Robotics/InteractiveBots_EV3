#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, UltrasonicSensor
from pybricks.parameters import *
from pybricks.tools import wait
from pybricks.media.ev3dev import SoundFile
import threading
import struct


# A helper function for converting stick values (0 to 255) to more usable numbers (-100 to 100)
def scale(val, src, dst):
    return (float(val - src[0]) / (src[1] - src[0])) * (dst[1] - dst[0]) + dst[0]

# LEGO Znap with a PS4 controller - The Dog
# 
# Created from scratch by Adam and Alex
# Visit our web site for detail - molex.bversion.com

ev3 = EV3Brick()
left_wheel = Motor(Port.A)
right_wheel = Motor(Port.D)

head_control = Motor(Port.C, Direction.COUNTERCLOCKWISE)
wall_sensor = UltrasonicSensor(Port.S3)

# Open the PS4 Controller file at /dev/input/event4 in binary mode
infile_path = "/dev/input/event4"
in_file = open(infile_path, "rb")

# Format of the event contains - unsigned long int, unsigned long int, 
# unsigned short, unsigned short, signed int
FORMAT = 'LLHHi' 
EVENT_SIZE = struct.calcsize(FORMAT)

def forward(speed,turn_angle):
        
    # When turn_sensor between -40 to 40, go straight
    # Turn right in scale between 40 to 140
    # Turn left in scale between -40 to -140
    # Self rotate to right between 140 to 220
    # Self rotate to left between -140 to -220
    # If the user turn over the limit 220 or -220, the robot will stop
    scale_factor = 0.5
    right_speed_alternator = 1
    left_speed_alternator = 1
    
    if turn_angle < 30 and turn_angle > -30:
        left_speed_alternator = 1
        right_speed_alternator = 1

    elif turn_angle > 30 and turn_angle < 150:
        right_speed_alternator = 1 - (turn_angle - 30)/100*0.8        

    elif turn_angle < -30 and turn_angle > -150:
        left_speed_alternator = 1 - (turn_angle + 40)/100*-0.8

    elif turn_angle > 150 and turn_angle < 210:
        right_speed_alternator = -1 
        left_speed_alternator = 1

    elif turn_angle < -150 and turn_angle > -210:
        right_speed_alternator = 1 
        left_speed_alternator = -1

    elif turn_angle > 210 or turn_angle < -210:
        right_speed_alternator = 0
        left_speed_alternator = 0
        ev3.speaker.beep()        

    if speed < 120 and speed > -120 :
        right_wheel.hold()
        left_wheel.hold()
    else:
        right_wheel.run(speed * right_speed_alternator * scale_factor)
        left_wheel.run(speed * left_speed_alternator* scale_factor)
    

def combo(pressed): # B or circle being pressed
    if pressed == True:
        left_wheel.run(1000)
        right_wheel.run(-1000)
        wait(1000)
        left_wheel.run(-1000)
        right_wheel.run(1000)
        wait(1000)
        left_wheel.run(1000)
        right_wheel.run(-1000)
        wait(1000)
        left_wheel.run(-1000)
        right_wheel.run(1000)
        wait(1000)
        left_wheel.run(0)
        right_wheel.run(0)

def Dog_bite(angry, bited):
    if angry > 40 and bited == 0:
        forward(0,0)
        ev3.speaker.play_file(SoundFile.DOG_BARK_2)
        head_control.run(1000)
        return 1
    elif angry < 40 and angry > 15 and bited == 0:
        forward(0,0)
        ev3.speaker.play_file(SoundFile.DOG_GROWL)
        return bited
    elif angry < 15 and bited == 1:
        head_control.run(-1000)
        wait(500)
        head_control.run(0)        
        return 0
    elif angry > 40 and bited == 1:
        forward(0,0)
        return bited
    else:
        return bited


# Important! Detect change of the status!!
# We was thinking how to detect button was held..
# Finally, we realize that type & code only trigger when the value change
# Thus, no value change, the button is being held

# If using function, there will be glitch - missing the status change
# while the programm is running, i.e. playing the voice
# We need to run this in parallel to capture the status change
# real time.

# Key mapping as shown below
# Type = 1    
# L1 - 310 (0,1)
# L2 - 312 (0,1)
# L3 - 317 (0,1)
# R1 - 311 (0,1)
# R2 - 313 (0,1)
# R3 - 318 (0,1)
# Triangle or Y- 307 (0,1)
# Square or X- 308 (0,1)
# Cross or A - 304 (0,1)
# Circle or B - 305 (0,1)
# Share - 314 (0,1)
# Option - 315 (0,1)
# PS - 316 (0,1)

# Type = 3
# Left Stick Y - 1 (Up 0 - Down 255)
# Left Stick X - 0 (Left 0 - Right 255)
# Right Stick Y - 4 (Up 0 - Down 255)
# Right Stick X - 3 (Left 0 - Right 255)
# R2 - 5 (0,255)
# L2 - 2 (0,255)
# dpad Up & Down - 17 (-1, 0 1)
# dpad Left & Right- 16 (-1, 0, 1)

pressed = False
trigger_dog = 0
speed = 0
speed_backwards = 0
speed_forwards = 0
turning = 0
out = 0


def PS4_Controller():
    global pressed
    global trigger_dog
    global speed
    global speed_backwards
    global speed_forwards
    global turning
    global out

    while True:        
        # Read from the file and unpack into five variable based on the format
        event = in_file.read(EVENT_SIZE)
        (tv_sec, tv_usec, ev_type, code, value) = struct.unpack(FORMAT, event)

        if ev_type == 1 and code == 311 and value == 1:  # 311 R1 pressed 
            trigger_dog =  45                  
            out = 1
        if ev_type == 1 and code == 311 and value == 0: # 311 R1 released 
            trigger_dog = 0        
            out = 0

        if ev_type == 1 and code == 310 and value == 1 and out == 0: #   310 L1 pressed
            trigger_dog =  35

        if ev_type == 1 and code == 310 and value == 0 and out == 0: # 310 L1 released 
            trigger_dog =  0
                
        if ev_type == 1 and code == 305 and value == 1: # B (circle) pressed
            pressed = True
            
        if ev_type == 1 and code == 305 and value == 0: # B  (circle) released
            pressed = False
                    
        if ev_type == 3 and code == 1: # left stick y for speed control
            if abs(value -128) <=5: 
                speed_forwards = 0
                speed_backwards=0
            elif value >= 128 : speed_forwards = (value-128) * 6
            else: speed_backwards = (value-128) * 6

            print (ev_type,code, value, speed_forwards,  speed_backwards)
            
        if ev_type == 3 and code == 0:      # left stick x
            turning = (value*360-(180*255))/255

PS4_Controller_Thread = threading.Thread(target = PS4_Controller) # using thread to read ps4 controller state
PS4_Controller_Thread.setDaemon = True
PS4_Controller_Thread.start()
        
bite = 0
while True:
    # Stop the remote sending new data which will induce overflow
    # If wait time too short, it will be always 'Wait' or send 
    # duplicate result

    speed = speed_forwards  + speed_backwards    
    #print("speed and turnning:" ,speed_forwards, speed_backwards, speed, turning)
    combo(pressed)
    forward(speed,turning)
    bite = Dog_bite(trigger_dog, bite)
    
in_file.close()
