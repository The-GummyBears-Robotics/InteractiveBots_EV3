#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import (Motor, UltrasonicSensor, TouchSensor, ColorSensor)
from pybricks.parameters import Port, Stop, Direction, Button, Color
from pybricks.tools import wait, StopWatch, DataLog
from pybricks.robotics import DriveBase
from pybricks.media.ev3dev import SoundFile

# This program uses the two PS4 sticks to control two EV3 Large Servo Motors using tank like controls

# Create the EV3 Brick
ev3 = EV3Brick()

# Create your objects here.
conveyor = Motor(Port.B)
tray = Motor(Port.C)

ultrasonic = UltrasonicSensor(Port.S1)
touch = TouchSensor(Port.S2)
color = ColorSensor(Port.S3)
card_in = False

while (True):
    if (color.reflection()>=60):
        print("hi")
        if card_in == False:
            ev3.speaker.play_file("confirm.wav")
            card_in = True
    
        if touch.pressed():
            while(ultrasonic.distance()>=50):
                conveyor.run(300)

            conveyor.stop()
            tray.run_time(500,1200)
            wait(5000)    
            tray.run_time(-500,1200)
    else:
        card_in = False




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