import cv2
import mediapipe as mp
import numpy as np
import socket
import threading
import time


## GEET CONFIGURATION
GEET_IP = "192.168.1.49"
UDP_PORT = 5005
GEET_STREAM_URL = f"http://{GEET_IP}:5000/video"
MANUAL_SPEED = 70
DEADZONE = 0.08

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


## MEDIAPIPE INITIALIZATION
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands = 2, min_detection_confidence = 0.75, min_tracking_confidence = 0.75)


## ZERO-LAG CONFIGURATION FOR GEET STREAMING
class LowLatencyGeetStream:
    def __init__(self, url):
        self.url = url
        self.frame = None
        self.connected = False
        self.running = True
        threading.Thread(target = self._update, daemon = True).start()

    def _update(self):
        while self.running:
            cap = cv2.VideoCapture(self.url)
            while self.running and cap.isOpened():
                cap.grab()
                ret, frm = cap.retrieve()
                if ret:
                    self.frame = cv2.resize(frm, (640, 480))
                    self.connected = True
                else:
                    self.connected = False
                    break
            cap.release()
            time.sleep(0.5)

    def get_frame(self):
        if self.connected and self.frame is not None:
            return self.frame.copy(), True
        blank = np.zeros((480, 640, 3), dtype = np.uint8)
        cv2.putText(blank, "CONNECTING TO ROVER CAM...", (110, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 255), 2)
        return blank, False


## WEBCAM INITIALIZATION
def open_laptop_cam():
    for idx in [0, 1]:
        cap = cv2.VideoCapture(idx)
        if cap.isOpened():
            return cap
    return None

laptop_cap = open_laptop_cam()
geet_stream = LowLatencyGeetStream(GEET_STREAM_URL)


## CONTROLS
manual_mode = False
estop_active = False
l_pwm, r_pwm = 0, 0
smooth_l, smooth_r = 0.0, 0.0
prev_time = time.time()

def send_udp(msg):
    try:
        sock.sendTo(msg.encode(), (GEET_IP, UDP_PORT))
    except Exception:
        pass

def is_fist(hand_lms):
    tips = [8, 12, 16, 20]
    curled = sum(1 for tip in tips if hand_lms.landmark[tip].y > hand_lms.landmark[tip - 2].y)
    return curled >= 3

def draw_gauge (img, x_pos, speed, label):
    top, bottom = 90, 390
    mid = (top + bottom) // 2
    cv2.rectangle(img, (x_pos, top), (x_pos + 24, bottom), (80, 80, 80), 2)
    cv2.line(img, (x_pos - 5, mid), (x_pos + 29, mid), (255, 255, 255), 1)
    if speed != 0:
        h = int(abs(speed)/100.0 * (mid - top))
        color = (0, 255, 0) if speed > 0 else (0, 140, 255)
        if speed > 0:
            cv2.rectangle(img, (x_pos + 2, mid - h), (x_pos + 22, mid), color, -1)
        else:
            cv2.rectangle(img, (x_pos + 2, mid), (x_pos + 22, mid + h), color, -1)

    cv2.putText(img, f"{label}:{speed}%", (x_pos - 20, bottom + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)


## MAIN DASHBOARD
while True:
    ret_l, frame_laptop = (laptop_cap.read() if laptop_cap and laptop_cap.isOpened() else (False, None))
    if not ret_l:
        frame_laptop = np.zeros((480, 640, 3), dtype = np.uint8)
        cv2.putText(frame_laptop, "LAPTOP CAMERA ERROR", (190, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    else:
        frame_laptop = cv2.flip(frame_laptop, 1)
        farme_laptop = cv2.resize(frame_laptop, (640, 480))

    frame_geet, geet_online = geet_stream.get_frame()

    target_l, target_r = 0, 0
    steering_active = False


    ## VIRTUAL STEERING WHEEL
    if not manual_mode and not estop_active and ret_l:
        rgb = cv2.cvtColor(frame_laptop, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks and len(results.multi_hand_landmarks) ==2:
            steering_active = True
            h1, h2 = results.multi_hand_landmarks[0], results.multi_hand_landmarks[1]
            l_hand, r_hand = (h1, h2) if h1.landmark[0].x < h2.landmark[0].x else (h2, h1)

            mp_draw.draw_landmarks(frame_laptop, l_hand, mp_hands.HAND_CONNECTIONS)
            mp_draw.draw_landmarks(frame_laptop, r_hand, mp_hands.HAND_CONNECTIONS)

            if is_fist(l_hand) or is_fist(r_hand):
                target_l, target_r = 0, 0
            else:
                avg_y = (l_hand.landmark[0].y + r_hand.landmark[0].y)/ 2.0
                offset = 0.5 - avg_y
                if abs(offset) < DEADZONE:
                    base_t = 0
                else:
                    norm_t = (abs(offset) - DEADZONE) / (0.5 - DEADZONE)
                    base_t = int(35 + (min(norm_t, 1.0) * 65))
                    if offset < 0:
                        base_t = -base_t

                tilt = l_hand.landmark[0].y - r_hand.landmark[0].y
                turn = int(tilt * 120)

                turn_factor = 1.0 - (min(abs(turn), 60) / 100.0)
                adjusted_throttle = int(base_t * turn_factor)

                target_l = max(min(adjusted_throttle + turn, 100), -100)
                target_r = max(min(adjusted_throttle - turn, 100), -100)
        else:
            target_l = int(target_l * 0.8) if abs(target_l) > 5 else 0
            target_r = int(target_r * 0.8) if abs(target_r) > 5 else 0


    ## KEYBOARD OVERRIDE AND EMERGENCY CONTROLS
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        send_udp("0,0")
        break
    elif key == 32: # Spacebar - Instant Stop
        estop_active = True
        target_l, target_r = 0, 0
        smooth_l, smooth_r = 0.0, 0.0
        send_udp("ESTOP")
    elif key == ord('r'):
        estop_active = False
        send_udp("RESET")
    elif key == ord('m'):
        manual_mode = not manual_mode
        target_l, target_r = 0, 0
        smooth_l, smooth_r = 0.0, 0.0

    if manual_mode and not estop_active:
        if key == ord('w'):
            target_l, target_r = MANUAL_SPEED, MANUAL_SPEED
        elif key == ord('s'):
            target_l, target_r = -MANUAL_SPEED, -MANUAL_SPEED
        elif key == ord('a'):
            target_l, target_r = -MANUAL_SPEED, MANUAL_SPEED
        elif key == ord('d'):
            target_l, target_r = MANUAL_SPEED, -MANUAL_SPEED
        elif key == ord('x'):
            target_l, target_r = 0, 0
        else:
            target_l, target_r = int(smooth_l), int(smooth_r)


    ## SMOOTHING PWM
    if estop_active:
        l_pwm, r_pwm = 0, 0
        send_udp("ESTOP")
    else:
        alpha = 0.35
        smooth_l = (alpha * target_l) + ((1 - alpha) * smooth_l)
        smooth_r = (alpha * target_r) + ((1 - alpha) * smooth_r)
        l_pwm = int(smooth_l) if abs(smooth_l) > 5 else 0
        r_pwm = int(smooth_r) if abs(smooth_r) > 5 else 0
        send_udp(f"{l_pwm}, {r_pwm}")


    ## DASHBOARD
    curr_time = time.time()
    fps = int(1.0 / max (curr_time - prev_time, 0.001))
    prev_time = curr_time

    draw_gauge(frame_laptop, 25, l_pwm, "LEFT")
    draw_gauge(frame_laptop, 590, r_pwm, "RIGHT")

    cv2.putText(frame_laptop, f"LOW-LATENCY AI | FPS:{fps}", (70, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    cv2.putText(frame_geet, f"ROVER CAM | {'ONLINE' if geet_online else 'OFFLINE'}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255) if geet_online else (0, 0, 255), 2)

    combined = np.hstack((frame_laptop, frame_geet))

    hud = np.zeros ((75, 1280, 3), dtype = np.uint8)

    if estop_active:
        state_str, color = "ESTOP LOCKED [PRESS 'R' TO RESET]", (0, 0, 255)
    elif manual_mode:
        state_str, color = "MANUAL OVERRIDE [W/A/S/D DRIVE | X BRAKE]", (0, 215, 255)
    else:
        state_str, color = f"VIRTUAL STEERING | ACTIVE: {steering_active}", (0, 255, 0)

    cv2.putText(hud, f"{state_str} || PWM L:{l_pwm}%", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    cv2.putText(hud, "HOTKEYS: [SPACE] E-Stop | [R] Reset | [M] Toggle Manual/Automation | [Q] Quit", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

    cv2.imshow("AirDrive Robot - Command Center", np.vstack((combined, hud)))

geet_stream.running = False
if laptop_cap:
    laptop_cap.release()
cv2.destroyAllWindows()
