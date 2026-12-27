import cv2
import socket
import threading
import time
import flask import Flask, Response
import RPi.GPIO as GPIO


## GPIO'S
LEFT_RPWM = 18
LEFT_LPWM = 13
RIGHT_RPWM = 12
RIGHT_LPWM = 19

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

for pin in [LEFT_RPWM, LEFT_LPWM, RIGHT_RPWM, RIGHT_LPWM]:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

FREQ = 1000

l_fwd = GPIO.PWM(LEFT_RPWM, FREQ)
l_rev = GPIO.PWM(LEFT_LPWM, FREQ)
r_fwd = GPIO.PWM(RIGHT_RPWM, FREQ)
r_rev = GPIO.PWM(RIGHT_LPWM, FREQ)

for pwm in [l_fwd, l_rev, r_fwd, r_rev]:
    pwm.start(0)


## FAILSAFE
last_command_time = time.time()
WATCHDOG_TIMEOUT = 0.30
emergency_halted = False

def set_motors(left_speed, right_speed):
    global emergency_halted

    if emergency_halted:
        left_speed, right_speed = 0, 0

    if left_speed > 0:
        l_fwd.ChangeDutyCycle(min(left_speed, 100))
        l_rev.ChangeDutyCycle(0)
    elif left_speed < 0:
        l_fwd.ChangeDutyCycle(0)
        l_rev.ChangeDutyCycle(min(abs(left_speed), 100))
    else:
        l_fwd.ChangeDutyCycle(0)
        l_rev.ChangeDutyCycle(0)

    if right_speed > 0:
        r_fwd.ChangeDutyCycle(min(right_speed, 100))
        r_rev.ChangeDutyCycle(0)
    elif right_speed < 0:
        r_fwd.ChangeDutyCycle(0)
        r_rev.ChangeDutyCycle(min(abs(right_speed), 100))
    else:
        r_fwd.ChangeDutyCycle(0)
        r_rev.ChangeDutyCycle(0)

def watchdog_loop():
    global last_command_time
    while True:
        if time.time() - last_command_time > WATCHDOG_TIMEOUT:
            set_motors(0, 0)
        time.sleep(0.05)

def udp_server():
    global last_command_time, emergency_halted
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", 5005))
    while True:
        data, _ = sock.recvfrom(1024)
        msg = data.decode().strip()
        last_command_time = time.time()

        if msg == "ESTOP":
            emergency_halted = True
            set_motors(0, 0)
        elif msg == "RESET":
            emergency_halted = False
        elif not emergency_halted:
            try:
                l_val, r_val = map(int, msg.split(","))
                set_motors(l_val, r_val)
            except ValueError:
                set_motors(0, 0)


## WEB SERVER
app = Flask(__name__)
camera = cv2.VideoCapture(0)
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 480)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)
camera.set(cv2.CAP_PROP_FPS, 30)

@app.route('/')
def index():
    return "<h3> AURA Robot Server Online. Stream at <a href = '/video'>/video<a></h3>"

def generate_frames():
    while True:
        success, frame = camera.read()
        if not success:
            continue

        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 50])
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/video')
def video_feed():
    return Response(generate_frames(), mimetype = 'multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    threading.Thread(target = watchdog_loop, daemon = True).start()
    threading.Thread(target = udp_server, daemon = True).start()
    try:
        app.run(host = '0.0.0.0', port = 5000, threaded = True)
    finally:
        set_motors(0, 0)
        GPIO.cleanup()