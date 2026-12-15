import time
import ros_robot_controller_sdk as rrc


board = rrc.Board(device="/dev/serial0", baudrate=1000000)

#Servo unten
print("Test: NUR Servo 1 bewegen...")

#mittig      0 Grad
board.pwm_servo_set_position(1.0, [[1, 1500]])
time.sleep(1)

#ganz rechts +55 Grad
board.pwm_servo_set_position(1.0, [[1, 2200]])
time.sleep(1)

#ganz links  -55 Grad
board.pwm_servo_set_position(1.0, [[1, 1000]])
time.sleep(1)

#mittig      0 Grad
board.pwm_servo_set_position(1.0, [[1, 1500]])
time.sleep(1)

print("Servo-Test beendet!")