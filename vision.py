#vision.py
import cv2
import numpy as np
import config

_IMAGE_CACHE = {}

def get_anh_mau_mau(anh_mau_path):
    if anh_mau_path not in _IMAGE_CACHE:
        img = cv2.imread(anh_mau_path)
        if img is None: return None
        _IMAGE_CACHE[anh_mau_path] = img
    return _IMAGE_CACHE[anh_mau_path]

def get_anh_mau_xam_va_canh(anh_mau_path):
    if anh_mau_path + "_edges" not in _IMAGE_CACHE:
        img_gray = cv2.imread(anh_mau_path, cv2.IMREAD_GRAYSCALE)
        if img_gray is None: return None
        edges_mau = cv2.Canny(img_gray, 50, 150)
        _IMAGE_CACHE[anh_mau_path + "_edges"] = edges_mau
    return _IMAGE_CACHE[anh_mau_path + "_edges"]

def tim_toa_do_anh(vung_chup, anh_mau_path, confidence=0.8):
    try:
        anh_mau = get_anh_mau_mau(anh_mau_path)
        if anh_mau is None or vung_chup is None: return None
        
        res = cv2.matchTemplate(vung_chup, anh_mau, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)
        
        if max_val >= confidence:
            h, w, _ = anh_mau.shape
            return (max_loc[0] + int(w / 2), max_loc[1] + int(h / 2))
    except: pass
    return None

def tim_hinh_anh(vung_chup, anh_mau_path, confidence=0.85):
    try:
        anh_mau = get_anh_mau_mau(anh_mau_path)
        if anh_mau is None or vung_chup is None: return False
        
        res = cv2.matchTemplate(vung_chup, anh_mau, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, _ = cv2.minMaxLoc(res)
        return max_val >= confidence
    except: return False
