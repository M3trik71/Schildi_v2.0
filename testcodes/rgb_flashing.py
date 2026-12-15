import time
import signal
import ros_robot_controller_sdk as rrc


start = True


def Stop(signum, frame):
    global start
    start = False
    print('???...')

board = rrc.Board(device="/dev/serial0", baudrate=1000000)

board.set_rgb([[1, 0, 0, 0], [2, 0, 0, 0]])
signal.signal(signal.SIGINT, Stop)


while True:

    board.set_rgb([[1, 255, 0, 0], [2, 255, 0, 0]])
    time.sleep(0.5)

    board.set_rgb([[1, 0, 0, 0], [2, 0, 0, 0]])
    time.sleep(0.5)
    

    board.set_rgb([[1, 0, 255, 0], [2, 0, 255, 0]])
    time.sleep(0.5)

    board.set_rgb([[1, 0, 0, 0], [2, 0, 0, 0]])
    time.sleep(0.5)
    

    board.set_rgb([[1, 0, 0, 255], [2, 0, 0, 255]])
    time.sleep(0.5)

    board.set_rgb([[1, 0, 0, 0], [2, 0, 0, 0]])
    time.sleep(0.5)
    

    board.set_rgb([[1, 255, 255, 0], [2, 255, 255, 0]])
    time.sleep(0.5)

    board.set_rgb([[1, 0, 0, 0], [2, 0, 0, 0]])
    time.sleep(0.5)

    if not start:

        board.set_rgb([[1, 0, 0, 0], [2, 0, 0, 0]])
        print('???')
        break