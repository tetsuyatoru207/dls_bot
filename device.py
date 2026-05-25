#device.py
import subprocess
import cv2
import numpy as np
import time
import random
import threading
import config
import os
import sys

CREATE_NO_WINDOW = 0x08000000

def connect_adb():
    print(f"[ADB] Đang kết nối tới {config.DEVICE_IP}...")
    result = subprocess.run(
        [config.ADB_PATH, "connect", config.DEVICE_IP], 
        capture_output=True, text=True, creationflags=CREATE_NO_WINDOW
    )
    if "connected" in result.stdout or "already connected" in result.stdout:
        return True
    return False

def check_va_sua_loi_adb():
    try:
        subprocess.run([config.ADB_PATH, "disconnect", config.DEVICE_IP], capture_output=True, timeout=2, creationflags=CREATE_NO_WINDOW)
        subprocess.run([config.ADB_PATH, "kill-server"], capture_output=True, timeout=2, creationflags=CREATE_NO_WINDOW)
        subprocess.run([config.ADB_PATH, "start-server"], capture_output=True, timeout=2, creationflags=CREATE_NO_WINDOW)
        time.sleep(1)
        return connect_adb()
    except:
        return False

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def take_screenshot():
    try:
        result = subprocess.run(
            [config.ADB_PATH, "-s", config.DEVICE_IP, "exec-out", "screencap", "-p"], 
            capture_output=True, timeout=2.0, creationflags=CREATE_NO_WINDOW
        )
        if result.returncode != 0 or not result.stdout: return None
        image_array = np.frombuffer(result.stdout, dtype=np.uint8)
        return cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    except:
        return None

def tao_toa_do_thuc(toa_do_goc, do_lech_max=15):
    x, y = toa_do_goc
    x_moi = x + random.randint(-do_lech_max, do_lech_max)
    y_moi = y + random.randint(-do_lech_max, do_lech_max)
    return x_moi, y_moi

def tap_khan_cap(x, y):
    rx, ry = tao_toa_do_thuc((x, y), do_lech_max=8)
    def thuc_thi_tap():
        subprocess.run(
            [config.ADB_PATH, "-s", config.DEVICE_IP, "shell", f"input tap {rx} {ry}"], 
            creationflags=CREATE_NO_WINDOW
        )
    threading.Thread(target=thuc_thi_tap, daemon=True).start()
    time.sleep(0.05)