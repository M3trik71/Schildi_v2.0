import time
import ros_robot_controller_sdk as rrc


board = rrc.Board(device="/dev/serial0", baudrate=1000000)


#Servo unten
print("Test: Mund Servo 2 bewegen...")
board.pwm_servo_set_position(0.2, [[2, 500]])
time.sleep(1)

board.pwm_servo_set_position(0.2, [[2, 1000]])
time.sleep(1)

board.pwm_servo_set_position(0.2, [[2, 500]])
time.sleep(1)

board.pwm_servo_set_position(0.2, [[2, 1000]])
time.sleep(1)

board.pwm_servo_set_position(0.2, [[2, 500]])
time.sleep(1)

print("Servo-Test beendet!")

