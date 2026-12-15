import time
import ros_robot_controller_sdk as rrc


board = rrc.Board(device="/dev/serial0", baudrate=1000000)


# ------------------------------ Definitions ------------------------------------

def standby_position(board, duration=1.0):
  """Fährt alle 4 Beine in die stromsparenste Ausgangsposition zurück"""
  # 4 = Bein hinten links   - Ausgangsposition
  board.bus_servo_set_position(duration, [[10, 500], [11, 520], [12, 740]])
  # 1 = Bein hinten rechts  - Ausgangsposition
  board.bus_servo_set_position(duration, [[1, 500], [3, 290], [2, 250]])
  # 6 = Bein vorne rechts   - Ausgangsposition
  board.bus_servo_set_position(duration, [[16, 500], [17, 500], [18, 225]])
  # 3 = Bein vorne links    - Ausgangsposition
  board.bus_servo_set_position(duration, [[8, 500], [14, 500], [15, 500]])
  time.sleep(duration)
  
  
def crawl_forward(
    board, cycles=1, step_time=0.4, place_time=0.25, return_standby=True
  ):
  """Führt den Crawl Gait nach vorne aus (Sequenz: HR -> VR -> HL -> VL)."""
  standby_position(board, duration=1.0)

  for _ in range(cycles):
    # ==================================================================
    # SCHRITT 1: Bein hinten rechts (ID 1, 3, 2) hebt an & nach vorne
    # ==================================================================
    board.bus_servo_set_position(step_time, [[1, 630], [3, 225], [2, 305]])
    board.bus_servo_set_position(step_time, [[16, 440], [17, 500], [18, 225]])
    board.bus_servo_set_position(step_time, [[10, 540], [11, 500], [12, 740]])
    board.bus_servo_set_position(step_time, [[8, 540], [14, 500], [15, 500]])
    time.sleep(step_time)

    # Bein hinten rechts absetzen
    board.bus_servo_set_position(place_time, [[1, 630], [3, 290], [2, 250]])
    time.sleep(place_time)

    # ==================================================================
    # SCHRITT 2: Bein vorne rechts (ID 16, 17, 18) hebt an & nach vorne
    # ==================================================================
    board.bus_servo_set_position(step_time, [[16, 590], [17, 435], [18, 280]])
    board.bus_servo_set_position(step_time, [[1, 540], [3, 290], [2, 250]])
    board.bus_servo_set_position(step_time, [[10, 580], [11, 500], [12, 740]])
    board.bus_servo_set_position(step_time, [[8, 580], [14, 500], [15, 500]])
    time.sleep(step_time)

    # Bein vorne rechts absetzen
    board.bus_servo_set_position(place_time, [[16, 590], [17, 500], [18, 225]])
    time.sleep(place_time)

    # ==================================================================
    # SCHRITT 3: Bein hinten links (ID 10, 11, 12) hebt an & nach vorne
    # ==================================================================
    board.bus_servo_set_position(step_time, [[10, 380], [11, 565], [12, 685]])
    board.bus_servo_set_position(step_time, [[1, 450], [3, 290], [2, 250]])
    board.bus_servo_set_position(step_time, [[16, 495], [17, 500], [18, 225]])
    board.bus_servo_set_position(step_time, [[8, 620], [14, 500], [15, 500]])
    time.sleep(step_time)

    # Bein hinten links absetzen
    board.bus_servo_set_position(place_time, [[10, 380], [11, 500], [12, 740]])
    time.sleep(place_time)

    # ==================================================================
    # SCHRITT 4: Bein vorne links (ID 8, 14, 15) hebt an & nach vorne
    # ==================================================================
    board.bus_servo_set_position(step_time, [[8, 390], [14, 565], [15, 445]])
    board.bus_servo_set_position(step_time, [[1, 370], [3, 290], [2, 250]])
    board.bus_servo_set_position(step_time, [[16, 400], [17, 500], [18, 225]])
    board.bus_servo_set_position(step_time, [[10, 460], [11, 500], [12, 740]])
    time.sleep(step_time)

    # Bein vorne links absetzen
    board.bus_servo_set_position(place_time, [[8, 390], [14, 500], [15, 500]])
    time.sleep(place_time)
     
    if return_standby:
      standby_position(board, duration=1.0)
    

def sonar_routine(board):
  """Lässt das Sonar also Servo1 bewegen"""
  board.pwm_servo_set_position(1.0, [[1, 1500]])
  time.sleep(1.5)
  board.pwm_servo_set_position(1.0, [[1, 2500]])
  time.sleep(1.5)
  board.pwm_servo_set_position(1.0, [[1, 500]])
  time.sleep(1.5)
  board.pwm_servo_set_position(1.0, [[1, 1500]])
  time.sleep(1.5)


def mouth_closed(board, duration=1.0):
  """Schließt den Mund"""
  board.pwm_servo_set_position(0.2, [[2, 500]])  #closed
  time.sleep(duration)
  
def mouth_open(board, duration=1.0):
  """Öffnet den Mund"""
  board.pwm_servo_set_position(0.2, [[2, 1000]]) #open
  time.sleep(duration)
  

def neck_movement(board):
  """Bewegt den Hals"""
  # 2 = Hals                - Ausgangsposition
  board.bus_servo_set_position(1, [[4, 500], [5, 150], [6, 100]])
  time.sleep(1)

  board.bus_servo_set_position(1, [[4, 650], [5, 350], [6, 200]])
  time.sleep(2)

  board.bus_servo_set_position(1, [[4, 350], [5, 350], [6, 200]])
  time.sleep(2)

  # 2 = Hals                - Ausgangsposition
  board.bus_servo_set_position(1, [[4, 500], [5, 150], [6, 100]])
  time.sleep(1)
  

def tail_movement(board):
  """Bewegt den Schwanz"""
  # 5 =  Schwanz            - Ausgangsposition
  board.bus_servo_set_position(1, [[13, 480]])
  time.sleep(1)

  board.bus_servo_set_position(1, [[13, 300]])
  time.sleep(2)

  board.bus_servo_set_position(1, [[13, 650]])
  time.sleep(2)

  # 5 =  Schwanz            - Ausgangsposition
  board.bus_servo_set_position(1, [[13, 480]])
  time.sleep(1)
  
  
def stand_up_movement_low(board):
  """Hebt den Roboter um 1cm"""  
  # 4 = Bein hinten links   - Ausgangsposition
  board.bus_servo_set_position(1, [[10, 500], [11, 400], [12, 690]])
  # 1 = Bein hinten rechts  - Ausgangsposition
  board.bus_servo_set_position(1, [[1, 500], [3, 400], [2, 300]])
  # 6 = Bein vorne rechts   - Ausgangsposition
  board.bus_servo_set_position(1, [[16, 500], [17, 700], [18, 325]])
  # 3 = Bein vorne links    - Ausgangsposition
  board.bus_servo_set_position(1, [[8, 500], [14, 340], [15, 400]]) 
  time.sleep(10)

def stand_up_movement_high(board):
  """Hebt den Roboter um 3cm"""  
  # 4 = Bein hinten links   - Ausgangsposition
  board.bus_servo_set_position(1, [[10, 500], [11, 200], [12, 540]])
  # 1 = Bein hinten rechts  - Ausgangsposition
  board.bus_servo_set_position(1, [[1, 500], [3, 650], [2, 450]])
  # 6 = Bein vorne rechts   - Ausgangsposition
  board.bus_servo_set_position(1, [[16, 500], [17, 850], [18, 400]])
  # 3 = Bein vorne links    - Ausgangsposition
  board.bus_servo_set_position(1, [[8, 500], [14, 190], [15, 300]]) 
  time.sleep(5)

  
def breast_lift(board):
  """Hebt die brust"""
  # 6 = Bein vorne rechts   - Ausgangsposition
  board.bus_servo_set_position(1, [[16, 500], [17, 850], [18, 400]])
  # 3 = Bein vorne links    - Ausgangsposition
  board.bus_servo_set_position(1, [[8, 500], [14, 190], [15, 300]])
  time.sleep(5)  
  # 6 = Bein vorne rechts   - Ausgangsposition 
  board.bus_servo_set_position(1, [[16, 500], [17, 500], [18, 225]])
  # 3 = Bein vorne links    - Ausgangsposition
  board.bus_servo_set_position(1, [[8, 500], [14, 500], [15, 500]])
  time.sleep(1)
  
  

    
# -------------------------------  Test  ----------------------------------



if __name__ == "__main__":
  standby_position(board, duration=1.0)
  stand_up_movement_low(board)
  #stand_up_movement_high(board)
  standby_position(board, duration=1.0)    
    
  #crawl_forward(board, cycles=2, return_standby=True)
  #stand_up_movement(board)
  #mouth_open(board, duration=0.5)
  #mouth_closed(board, duration=0.5)
  #neck_movement(board)
  #tail_movement(board)
  #sonar_routine
  #breast_lift(board)
  
  
  
  
# ------------------------------------------------------------------

# 16 = Servo vorne rechts Horizontal  - max 150 bis 600
# bei 150 ist der Arm in der horizontalen ganz hinten richtung Schwanz, bei 500 ist dieser mittig und bei 600 ganz nach vorne richtung Kopf

# 17 = Servo vorne rechts Beuger      - max 400 bis 800
# bei 400 ist dieser ganz angezogen, bei 500 mittig vertikal nach oben und bei 800 ist dieser nach unten geschwenkt

# 18 = Servo vorne rechts Finger      - max 225 bis 475
# bei 225 sind die Finger eingefahren, bei 475 sind sie geöffnet 


# 08 = Servo vorne links Horizontal   - max 800 bis 350   - 500 ist mitte
# bei 800 ist der Arm in der horizontalen ganz hinten richtung Schwanz, bei 500 ist dieser mittig und bei 350 ganz nach vorne richtung Kopf

# 14 = Servo vorne links Beuger       - max 650 bis 150
# bei 650 ist dieser ganz angezogen, bei 500 mittig vertikal nach oben und bei 150 ist dieser nach unten geschwenkt

# 15 = Servo vorne links Finger       - max 500 bis 250   
# bei 500 sind die Finger eingefahren, bei 250 sind sie geöffnet 


# 1  = Servo hinten rechts Horizontal - max 350 bis 750   - 500 ist mitte
# bei 350 ist der Arm in der horizontalen ganz hinten richtung Schwanz, bei 500 ist dieser mittig und bei 750 ganz nach vorne richtung Kopf.

# 3  = Servo hinten rechts Beuger     - max 200 bis 650
# bei 200 ist dieser ganz angezogen, bei 290 mittig vertikal nach oben und bei 650 ist dieser nach unten geschwenkt.

# 2  = Servo hinten rechts Finger     - max 250 bis 500   
# bei 250 sind die Finger eingefahren, bei 500 sind sie geöffnet. 


# 10 = Servo hinten links Horizontal  - max 650 bis 250   - 500 ist mitte
# bei 650 ist der Arm in der horizontalen ganz hinten richtung Schwanz, bei 500 ist dieser mittig und bei 250 ganz nach vorne richtung Kopf.

# 11 = Servo hinten links Beuger      - max 650 bis 200
# bei 650 ist dieser ganz angezogen, bei 520 mittig vertikal nach oben und bei 200 ist dieser nach unten geschwenkt.

# 12 = Servo hinten links Finger      - max 740 bis 490   
# bei 740 sind die Finger eingefahren, bei 490 sind sie geöffnet. 


# ------------------------------------------------------------------












  
  
  
  
  
  