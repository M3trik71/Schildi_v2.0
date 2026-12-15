import time
import ros_robot_controller_sdk as rrc

# Board initialisieren
board = rrc.Board(device="/dev/ttyAMA0", baudrate=1000000)

try:
    
  
    print("hoch heben")
    board.bus_servo_set_position(1.5, [[7, 700], [8, 300], [9, 100]])       # vorne links
    board.bus_servo_set_position(1.5, [[16, 300], [17, 750], [18, 900]])    # vorne rechts
    board.bus_servo_set_position(1.5, [[1, 500], [2, 300], [3, 100]])       # hinten links
    board.bus_servo_set_position(1.5, [[10, 500], [11, 750], [12, 900]])    # hinten rechts
    time.sleep(5.0) 
  
  
  
    print("vorne rechts")
    
    board.bus_servo_set_position(1.0, [[16, 300], [17, 900], [18, 1000]])   # vorne rechts
    time.sleep(1.0)
    
    board.bus_servo_set_position(1.0, [[16, 400], [17, 900], [18, 1000]])   # vorne rechts
    time.sleep(1.0)

    board.bus_servo_set_position(1.0, [[16, 400], [17, 750], [18, 900]])   # vorne rechts
    time.sleep(3.0)
    
    
    print("hinten links")

    board.bus_servo_set_position(1.0, [[1, 500], [2, 150], [3, 0]])        # hinten links
    time.sleep(1.0)

    board.bus_servo_set_position(1.0, [[1, 200], [2, 150], [3, 0]])        # hinten links
    time.sleep(1.0)

    board.bus_servo_set_position(1.5, [[1, 200], [2, 300], [3, 100]])       # hinten links
    time.sleep(3.0) 
    
    
    
    
    
    
    board.bus_servo_set_position(1.0, [[16, 100], [17, 750], [18, 900]])   # vorne rechts
    time.sleep(1.0)
    

    print("hinten links")

    board.bus_servo_set_position(1.5, [[1, 500], [2, 300], [3, 100]])       # hinten links
    time.sleep(1.0)
    
    
    
    
    
    print("Ausgangsposition")
    board.bus_servo_set_position(1.5, [[7, 700], [8, 150], [9, 0]])         # vorne links
    board.bus_servo_set_position(1.5, [[16, 300], [17, 900], [18, 1000]])   # vorne rechts
    board.bus_servo_set_position(1.5, [[1, 500], [2, 150], [3, 0]])         # hinten links
    board.bus_servo_set_position(1.5, [[10, 500], [11, 900], [12, 1000]])   # hinten rechts
    time.sleep(2.0)
    
    
    

    #print("hoch heben")
    #board.bus_servo_set_position(1.5, [[7, 700], [8, 300], [9, 100]])       # vorne links
    #board.bus_servo_set_position(1.5, [[16, 300], [17, 750], [18, 900]])    # vorne rechts
    #board.bus_servo_set_position(1.5, [[1, 500], [2, 300], [3, 100]])       # hinten links
    #board.bus_servo_set_position(1.5, [[10, 500], [11, 750], [12, 900]])    # hinten rechts
    #time.sleep(5.0)





    #print("Zurueck in Ausgangsposition")
    #board.bus_servo_set_position(1.5, [[7, 700], [8, 150], [9, 0]])         # vorne links
    #board.bus_servo_set_position(1.5, [[16, 300], [17, 900], [18, 1000]])   # vorne rechts
    #board.bus_servo_set_position(1.5, [[1, 500], [2, 150], [3, 0]])         # hinten links
    #board.bus_servo_set_position(1.5, [[10, 500], [11, 900], [12, 1000]])   # hinten rechts
    #time.sleep(2.0)

    #print("Bewegung abgeschlossen!")
     


    #print("Hals bewegen")   
    
    #Hals
    #board.bus_servo_set_position(1.0, [[4, 500], [5, 260], [6, 420]])  #Hals oben max.
    #time.sleep(1.5)
    
    #board.bus_servo_set_position(1.0, [[4, 500], [5, 480], [6, 600]])  #Hals neutral.
    #time.sleep(1.5)
    
    #board.bus_servo_set_position(1.0, [[4, 500], [5, 650], [6, 800]])  #Hals unten max.
    #time.sleep(1.5)    
    
    #board.bus_servo_set_position(1.0, [[4, 500], [5, 260], [6, 420]])
    #time.sleep(1.5)

    #print("Ausgangsposition")
    
    #board.bus_servo_set_position(1.5, [[7, 700], [8, 150], [9, 000]])        #vorne links
    #board.bus_servo_set_position(1.5, [[16, 300], [17, 900], [18, 1000]])    #vorne rechts
    #board.bus_servo_set_position(1.5, [[1, 500], [2, 150], [3, 000]])        #hinten links
    #board.bus_servo_set_position(1.5, [[10, 500], [11, 900], [12, 1000]])    #hinten rechts

    #time.sleep(2.0)
    
    #print("hoch heben")
        
    #board.bus_servo_set_position(1.5, [[7, 700], [8, 300], [9, 100]])        #vorne links
    #board.bus_servo_set_position(1.5, [[16, 300], [17, 750], [18, 900]])     #vorne rechts
    #board.bus_servo_set_position(1.5, [[1, 500], [2, 300], [3, 100]])        #hinten links
    #board.bus_servo_set_position(1.5, [[10, 500], [11, 750], [12, 900]])     #hinten rechts    
    
    #time.sleep(10.0)  
    
    
    
    #print("Ausgangsposition")
    
    #board.bus_servo_set_position(1.5, [[7, 700], [8, 150], [9, 000]])        #vorne links
    #board.bus_servo_set_position(1.5, [[16, 300], [17, 900], [18, 1000]])    #vorne rechts
    #board.bus_servo_set_position(1.5, [[1, 500], [2, 150], [3, 000]])        #hinten links
    #board.bus_servo_set_position(1.5, [[10, 500], [11, 900], [12, 1000]])    #hinten rechts

    #time.sleep(2.0)
    
    
    #print("Bewegung abgeschlossen!")
    
    

    #vorne links
    #board.bus_servo_set_position(0.5, [[7, 500], [8, 120], [9, 000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[7, 800], [8, 120], [9, 000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[7, 300], [8, 120], [9, 000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[7, 500], [8, 120], [9, 000]])
    #time.sleep(1.0)

    #vorne rechts
    #board.bus_servo_set_position(0.5, [[16, 500], [17, 900], [18, 1000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[16, 700], [17, 900], [18, 1000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[16, 200], [17, 900], [18, 1000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[16, 500], [17, 900], [18, 1000]])
    #time.sleep(1.0)
 
    #hinten links
    #board.bus_servo_set_position(0.5, [[1, 500], [2, 120], [3, 000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[1, 700], [2, 120], [3, 000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[1, 200], [2, 120], [3, 000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[1, 500], [2, 120], [3, 000]])
    #time.sleep(1.0) 

    #hinten rechts
    #board.bus_servo_set_position(0.5, [[10, 500], [11, 900], [12, 1000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[10, 800], [11, 900], [12, 1000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[10, 300], [11, 900], [12, 1000]])
    #time.sleep(1.0)
    #board.bus_servo_set_position(0.5, [[10, 500], [11, 900], [12, 1000]])
    #time.sleep(1.0)

    #Hals
    #board.bus_servo_set_position(1.0, [[4, 500], [5, 300], [6, 500]])
    #time.sleep(1.5)
    #board.bus_servo_set_position(1.0, [[4, 500], [5, 120], [6, 500]])
    #time.sleep(1.5)
    #board.bus_servo_set_position(1.0, [[4, 200], [5, 120], [6, 500]])
    #time.sleep(1.5)
    #board.bus_servo_set_position(1.0, [[4, 500], [5, 120], [6, 500]])
    #time.sleep(1.5) 

    #Schwanz
    #board.bus_servo_set_position(1.0, [[13, 500], [14, 850], [15, 500]])
    #time.sleep(1.5)
    #board.bus_servo_set_position(1.0, [[13, 500], [14, 850], [15, 500]])
    #time.sleep(1.5)
    #board.bus_servo_set_position(1.0, [[13, 300], [14, 500], [15, 500]])
    #time.sleep(1.5)
    #board.bus_servo_set_position(1.0, [[13, 500], [14, 500], [15, 500]])
    #time.sleep(1.5)


except KeyboardInterrupt:
    print("Test abgebrochen.")
    
    