import time
import ros_robot_controller_sdk as rrc

# Board initialisieren
board = rrc.Board(device="/dev/ttyAMA0", baudrate=1000000)

# ------------------------------------------------------------------

# 1  = Servo hinten rechts Horizontal - max 350 bis 750
# 2  = Servo hinten rechts Finger     - max 000 bis 550
# 3  = Servo hinten rechts Beuger     - max 290 bis 850

# 10 = Servo hinten links Horizontal  - max 500 mittig
# 11 = Servo hinten links Beuger      - max 550 bis 
# 12 = Servo hinten links Finger      - max 500 bis 800

# 08 = Servo vorne links Horizontal
# 14 = Servo vorne links Beuger 
# 15 = Servo vorne links Finger 

# 16 = Servo vorne rechts Horizontal  - max 500 mittig
# 17 = Servo vorne rechts Beuger      - max 500 bis 
# 18 = Servo vorne rechts Finger      - max 500 bis 800

# 4  = Servo Hals Horizontal          - max 500 mittig
# 5  = Servo Hals Beuger              - max 100 bis 500
# 6  = Servo Kopf Nicken              - max 70  bis 400

# 13  = Schwanz                       - 300 - 480 - 650



# ------------------------------------------------------------------

# 3 = Bein vorne links    - Ausgangsposition

#board.bus_servo_set_position(1, [[8, 480], [14, 500], [15, 500]])
#time.sleep(1)

# 6 = Bein vorne rechts  - Ausgangsposition

#board.bus_servo_set_position(1, [[16, 500], [17, 500], [18, 200]])
#time.sleep(1)

# 4 = Bein hinten links   - Ausgangsposition

#board.bus_servo_set_position(1, [[10, 500], [11, 500], [12, 800]])
#time.sleep(1)

# 1 = Bein hinten rechts  - Ausgangsposition

#board.bus_servo_set_position(1, [[1, 500], [2, 250], [3, 290]])
#time.sleep(1)

# 2 = Hals                - Ausgangsposition

#board.bus_servo_set_position(1, [[4, 500], [5, 100], [6, 70]])
#time.sleep(1)

# 5 =  Schwanz            - Ausgangsposition

#board.bus_servo_set_position(1, [[13, 480]])
#time.sleep(1)

# 7 = Mund
#board.pwm_servo_set_position(0.2, [[2, 500]])
#time.sleep(1)




# ------------------------------------------------------------------


# 5 =  Schwanz            - Ausgangsposition
#board.bus_servo_set_position(1, [[13, 480]])
#time.sleep(1)

#board.bus_servo_set_position(1, [[13, 300]])
#time.sleep(2)

#board.bus_servo_set_position(1, [[13, 650]])
#time.sleep(2)

# 5 =  Schwanz            - Ausgangsposition
#board.bus_servo_set_position(1, [[13, 480]])
#time.sleep(1)



#time.sleep(10)



# 2 = Hals                - Ausgangsposition
#board.bus_servo_set_position(1, [[4, 500], [5, 130], [6, 100]])
#time.sleep(1)

#board.bus_servo_set_position(1, [[4, 650], [5, 350], [6, 200]])
#time.sleep(6)

#board.bus_servo_set_position(1, [[4, 350], [5, 350], [6, 200]])
#time.sleep(6)

# 2 = Hals                - Ausgangsposition
#board.bus_servo_set_position(1, [[4, 500], [5, 130], [6, 100]])
#time.sleep(1)


#time.sleep(10)


# 7 = Mund
#board.pwm_servo_set_position(0.2, [[2, 500]])
#time.sleep(1)

#board.pwm_servo_set_position(0.2, [[2, 1000]])
#time.sleep(1)

#board.pwm_servo_set_position(0.2, [[2, 500]])
#time.sleep(1)

#board.pwm_servo_set_position(0.2, [[2, 1000]])
#time.sleep(1)

#board.pwm_servo_set_position(0.2, [[2, 500]])
#time.sleep(1)

#board.pwm_servo_set_position(0.2, [[2, 500]])
#time.sleep(1)





# 4 = Bein hinten links   - Ausgangsposition
board.bus_servo_set_position(1, [[10, 500], [11, 500], [12, 740]])
# 1 = Bein hinten rechts  - Ausgangsposition
board.bus_servo_set_position(1, [[1, 500], [2, 250], [3, 290]])
# 6 = Bein vorne rechts   - Ausgangsposition
board.bus_servo_set_position(1, [[16, 500], [17, 500], [18, 225]])
# 3 = Bein vorne links    - Ausgangsposition
board.bus_servo_set_position(1, [[8, 500], [14, 500], [15, 500]])


time.sleep(1)


# hochheben - 10cm
board.bus_servo_set_position(1, [[10, 500], [11, 200], [12, 550]])
board.bus_servo_set_position(1, [[1, 500], [2, 450], [3, 600]])
board.bus_servo_set_position(1, [[16, 500], [17, 850], [18, 450]])
board.bus_servo_set_position(1, [[8, 500], [14, 200], [15, 300]])


time.sleep(6)



# 4 = Bein hinten links   - Ausgangsposition
board.bus_servo_set_position(1, [[10, 500], [11, 500], [12, 740]])
# 1 = Bein hinten rechts  - Ausgangsposition
board.bus_servo_set_position(1, [[1, 500], [2, 250], [3, 290]])
# 6 = Bein vorne rechts   - Ausgangsposition
board.bus_servo_set_position(1, [[16, 500], [17, 500], [18, 225]])
# 3 = Bein vorne links    - Ausgangsposition
board.bus_servo_set_position(1, [[8, 500], [14, 500], [15, 500]])




# ------------------------------------------------------------------

# hochheben - cm

#board.bus_servo_set_position(1, [[10, 500], [11, 300], [12, 550]])
#board.bus_servo_set_position(1, [[1, 500], [2, 350], [3, 600]])
#board.bus_servo_set_position(1, [[16, 500], [17, 750], [18, 450]])
#board.bus_servo_set_position(1, [[8, 500], [14, 300], [15, 400]])

#time.sleep(6)

# ------------------------------------------------------------------
