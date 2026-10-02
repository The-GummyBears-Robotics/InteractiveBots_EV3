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
#!/usr/bin/env pybricks-micropython
"""
Candy vending machine (EV3)

1. Insert a credit card under the color sensor -> the brick plays a sound.
2. Press the touch button -> the conveyor runs and loads the candy.
3. When the ultrasonic sensor sees the candy (or after a timeout),
   the conveyor stops and the tray opens.
4. Once the candy is taken (ultrasonic sees nothing), the tray closes.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, UltrasonicSensor, TouchSensor, ColorSensor
from pybricks.parameters import Port
from pybricks.tools import wait, StopWatch

# ---------- Settings (change these to tune the machine) ----------
CARD_REFLECTION = 60      # reflection % that means "a credit card is here"
CANDY_DISTANCE = 50       # mm: candy is closer than this = candy is there
CONVEYOR_SPEED = 300      # deg/s
CONVEYOR_TIMEOUT = 5000   # ms: give up if the candy never arrives
TRAY_SPEED = 500          # deg/s
TRAY_TIME = 1200          # ms to open or close the tray
TRAY_OPEN_WAIT = 3000     # ms to wait after the tray opens before checking
CLEAR_TIME = 1000         # ms the tray must stay empty before it closes

VOLUME = 100              # speaker volume, 0-100
ARRIVED_TUNE = ["C5/8", "E5/8", "G5/8", "C6/4"]   # rising chime when candy arrives

DEBUG = True             # set to False to turn off sensor printouts
DEBUG_INTERVAL = 250      # ms between printouts

# ---------- Setup ----------
ev3 = EV3Brick()
ev3.speaker.set_volume(VOLUME)

conveyor = Motor(Port.B)
tray = Motor(Port.C)

ultrasonic = UltrasonicSensor(Port.S1)
touch = TouchSensor(Port.S2)
color_sensor = ColorSensor(Port.S3)

timer = StopWatch()
debug_timer = StopWatch()


# ---------- Debug ----------
def debug(state):
    """Print both sensor readings, at most once every DEBUG_INTERVAL ms."""
    if not DEBUG or debug_timer.time() < DEBUG_INTERVAL:
        return
    debug_timer.reset()
    print(state,
          "| color:", color_sensor.reflection(),
          "| ultra:", ultrasonic.distance(), "mm")


# ---------- Helpers ----------
def card_present():
    """True when the color sensor sees a credit card."""
    return color_sensor.reflection() >= CARD_REFLECTION


def candy_detected():
    """True when the ultrasonic sensor sees candy."""
    return ultrasonic.distance() < CANDY_DISTANCE


def load_candy():
    """Run the conveyor until the candy reaches the ultrasonic sensor.

    Returns True if the candy arrived, False if we timed out.
    """
    timer.reset()
    conveyor.run(CONVEYOR_SPEED)
    arrived = True
    while not candy_detected():
        debug("LOADING")
        if timer.time() > CONVEYOR_TIMEOUT:
            arrived = False
            break
        wait(10)
    conveyor.stop()
    print("Candy arrived" if arrived else "Timed out: no candy")
    return arrived


def wait_until_candy_taken():
    """Wait until the tray has been empty for CLEAR_TIME in a row.

    Needing it clear for a whole second stops a hand passing by,
    or one noisy reading, from closing the tray too early.
    """
    timer.reset()
    while timer.time() < CLEAR_TIME:
        debug("TRAY OPEN")
        if candy_detected():
            timer.reset()   # still there, start counting again
        wait(10)


def serve_candy():
    """Open the tray, wait for the candy to be taken, close the tray."""
    print("Opening tray")
    tray.run_time(TRAY_SPEED, TRAY_TIME)     # open
    wait(TRAY_OPEN_WAIT)                     # give time to reach the candy
    wait_until_candy_taken()
    print("Candy taken, closing tray")
    tray.run_time(-TRAY_SPEED, TRAY_TIME)    # close


def wait_for_release():
    """Wait until the touch button is let go, so one press = one candy."""
    while touch.pressed():
        wait(10)


# ---------- Main loop ----------
card_in = False

while True:
    debug("CARD IN" if card_in else "WAITING")

    if card_present():
        # Play the sound only once per card
        if not card_in:
            print("Card detected")
            ev3.speaker.play_file("confirm.wav")
            card_in = True

        if touch.pressed():
            print("Button pressed, loading candy")
            if load_candy():
                ev3.speaker.play_notes(ARRIVED_TUNE, tempo=180)
            else:
                ev3.speaker.beep()   # candy never reached the sensor
            serve_candy()            # open the tray either way
            wait_for_release()
    else:
        if card_in:
            print("Card removed")
        card_in = False

    wait(10)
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