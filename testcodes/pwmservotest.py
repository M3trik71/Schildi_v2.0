import time
import ros_robot_controller_sdk as rrc


board = rrc.Board(device="/dev/serial0", baudrate=1000000)

#Servo unten
print("Test: NUR Servo 1 bewegen...")
board.pwm_servo_set_position(1.0, [[1, 1500]])
time.sleep(1.5)

#ganz rechts
board.pwm_servo_set_position(1.0, [[1, 2200]])
time.sleep(1.5)

#ganz links
board.pwm_servo_set_position(1.0, [[1, 1000]])
time.sleep(1.5)

board.pwm_servo_set_position(1.0, [[1, 1500]])
time.sleep(1.5)


#Servo unten
print("Test: NUR Servo 2 bewegen...")
board.pwm_servo_set_position(1.0, [[2, 1500]])
time.sleep(1.5)

board.pwm_servo_set_position(1.0, [[2, 2500]])
time.sleep(1.5)

board.pwm_servo_set_position(1.0, [[2, 500]])
time.sleep(1.5)

board.pwm_servo_set_position(1.0, [[2, 1500]])
time.sleep(1.5)


print("Servo-Test beendet!")