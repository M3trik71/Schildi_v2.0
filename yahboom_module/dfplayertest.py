from dfplayer import DFPlayer
import serial
import time

ser = serial.Serial("/dev/serial0", 9600)
player = DFPlayer(ser)

player.set_volume(20)
player.play(1)

time.sleep(10)