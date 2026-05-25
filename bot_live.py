#bot_live.py
import sys
import io
import os
import time
import random
import cv2
import device
import vision
import config
from controller import DLSController

try:
    import pytesseract
except ImportError:
    pass

def main():
    print("[HỆ THỐNG] Khởi động Bot (Bản Native/Win32API + 🛡️ ANTI-BAN TỐI ƯU)...")
    che_do_chay = os.environ.get("BOT_MODE", "live_concede")
    
    # 🔥 FIX LỖI 1: Khởi tạo xí ngầu ngay lúc bật Bot
    if che_do_chay == "live_mix":
        current_match_mode = random.choices(["live_concede", "live_full"], weights=[0.7, 0.3])[0]
    else:
        current_match_mode = che_do_chay
        
    print(f"[CẤU HÌNH] Kịch bản ban đầu: {che_do_chay.upper()} -> Trận hiện tại đá: {current_match_mode.upper()}")
    
    tay_cam = DLSController()
    lan_quet_dong_ho_cu = 0 
    
    while True:
        # Cập nhật chế độ Live từ Dashboard
        try:
            if os.path.exists("current_mode.txt"):
                with open("current_mode.txt", "r", encoding="utf-8") as f:
                    mode_moi = f.read().strip()
                    if mode_moi in ["live_concede", "live_full", "live_mix"] and mode_moi != che_do_chay:
                        che_do_chay = mode_moi
                        print(f"🔄 [CẬP NHẬT] Đã chuyển đổi kịch bản trên Dashboard sang: {che_do_chay.upper()}")
                        
                        # 🔥 FIX LỖI 2: Nếu đổi sang Mix trên bảng điều khiển, tung xúc xắc luôn
                        if che_do_chay == "live_mix":
                            current_match_mode = random.choices(["live_concede", "live_full"], weights=[0.7, 0.3])[0]
                        else:
                            current_match_mode = che_do_chay
        except Exception:
            pass

        try:
            img_full = device.take_screenshot()
            if img_full is None:
                time.sleep(1.0) 
                continue
                
            # ==========================================================
            # TẦNG 1: XỬ LÝ LỖI GAME & DỌN RÁC
            # ==========================================================
            danh_sach_rac = [
                (config.ANH_CLAIM_PRIZE, "Nhận thưởng"),
                (config.ANH_LOGO_GAME, "Bật Game"),
                (config.ANH_X_ACCOUNT_GG, "Tắt popup GG"),
                (config.ANH_LOI_OK, "Nút OK (Lỗi)"),
                (config.ANH_LOI_RETRY, "Nút Retry (Mất mạng)"),
                (config.ANH_NUT_DISCARD, "Hủy thẻ Discard"),
                (config.ANH_NUT_NO, "Từ chối No"),
                (config.ANH_X_CLOSE_OFFER, "Tắt Quảng cáo (X)"),
                (config.ANH_CONTINUE_1, "Bỏ qua continue log acc")
            ]
            
            da_don_rac = False
            for anh_mau, ten_rac in danh_sach_rac:
                toa_do_rac = vision.tim_toa_do_anh(img_full, anh_mau, confidence=0.75)
                if toa_do_rac:
                    print(f"⚠️ [SỰ CỐ] Phát hiện {ten_rac}! Đang dọn dẹp...")
                    tay_cam.cuong_che_buong_analog()
                    device.tap_khan_cap(toa_do_rac[0], toa_do_rac[1]) 
                    da_don_rac = True
                    time.sleep(random.uniform(1.2, 1.8)) 
                    break 
            
            if da_don_rac: continue 

            # ==========================================================
            # TẦNG 2: THAY NGƯỜI, RESUME, SKIP & REPLAY
            # ==========================================================
            toa_do_change = vision.tim_toa_do_anh(img_full, getattr(config, 'ANH_CHANGE_PLAYER', 'assets/change_player.png'), confidence=0.85)
            if toa_do_change:
                print("🔄 [THAY NGƯỜI] Dùng hệ thống phím thay người...")
                tay_cam.thay_nguoi_nhanh()
                time.sleep(random.uniform(0.8, 1.3))
                continue

            toa_do_manual = vision.tim_toa_do_anh(img_full, config.ANH_MANUAL, confidence=0.80)
            if toa_do_manual:
                print("⏪ [REPLAY] Bị kẹt! Chạm ADB vào nút Pause để thoát...")
                tay_cam.cuong_che_buong_analog()
                device.tap_khan_cap(config.TOA_DO_PAUSE[0], config.TOA_DO_PAUSE[1])
                time.sleep(random.uniform(1.0, 1.5))
                continue
            
            toa_do_skip = vision.tim_toa_do_anh(img_full, config.ANH_TAP_TO_SKIP, confidence=0.85)
            if toa_do_skip:
                print("⏩ [SPEED] Bỏ qua chào sân...")
                tay_cam.cuong_che_buong_analog()
                device.tap_khan_cap(toa_do_skip[0], toa_do_skip[1])
                time.sleep(random.uniform(0.5, 0.9))
                continue

            if current_match_mode == "live_full":
                toa_do_resume_nhanh = vision.tim_toa_do_anh(img_full, getattr(config, 'ANH_RESUME', 'assets/resume.png'), confidence=0.80)
                if toa_do_resume_nhanh:
                    print("▶️ [FULL TRẬN] Bấm Resume tiếp tục hiệp đấu...")
                    tay_cam.cuong_che_buong_analog()
                    device.tap_khan_cap(toa_do_resume_nhanh[0], toa_do_resume_nhanh[1])
                    time.sleep(random.uniform(1.2, 1.7))
                    continue

            toa_do_continue = vision.tim_toa_do_anh(img_full, config.ANH_CONTINUE)
            if toa_do_continue:
                print("🏁 [KẾT THÚC] Bấm Continue...")
                tay_cam.cuong_che_buong_analog()
                device.tap_khan_cap(toa_do_continue[0], toa_do_continue[1])
                time.sleep(random.uniform(2.0, 3.0)) 
                continue

            # ==========================================================
            # TẦNG 3: TRONG TRẬN ĐẤU & XỬ LÝ PAUSE CONCEDE
            # ==========================================================
            x_c, y_c = config.VUNG_CONCEDE['left'], config.VUNG_CONCEDE['top']
            w_c, h_c = config.VUNG_CONCEDE['width'], config.VUNG_CONCEDE['height']
            vung_concede_crop = img_full[y_c:y_c+h_c, x_c:x_c+w_c]
            toa_do_concede_local = vision.tim_toa_do_anh(vung_concede_crop, config.ANH_CONCEDE, confidence=0.92)
            
            if toa_do_concede_local:
                tay_cam.cuong_che_buong_analog()
                
                # Logic Quyết định Concede hay Resume dựa vào cục xúc xắc
                if current_match_mode == "live_concede":
                    print("⏬ [HẠ TIER] Đã thấy nút Concede. Đang xác nhận thoát trận...")
                    toa_do_thuc_x = x_c + toa_do_concede_local[0]
                    toa_do_thuc_y = y_c + toa_do_concede_local[1]
                    
                    device.tap_khan_cap(toa_do_thuc_x, toa_do_thuc_y)
                    time.sleep(random.uniform(1.2, 1.8))
                    device.tap_khan_cap(config.TOA_DO_YES_XAC_NHAN[0], config.TOA_DO_YES_XAC_NHAN[1])
                    time.sleep(random.uniform(3.5, 4.5)) 
                else:
                    print("▶️ [FULL TRẬN] Đang ở Menu Pause. Tìm nút Resume để trở lại sân...")
                    toa_do_resume = vision.tim_toa_do_anh(img_full, getattr(config, 'ANH_RESUME', 'assets/resume.png'), confidence=0.80)
                    if toa_do_resume: 
                        device.tap_khan_cap(toa_do_resume[0], toa_do_resume[1])
                    else: 
                        device.tap_khan_cap(config.TOA_DO_PAUSE[0], config.TOA_DO_PAUSE[1])
                    time.sleep(random.uniform(1.2, 1.8))
                continue

            # 🛠️ CẮT VÙNG PAUSE THƯỜNG VÀ PAUSE XÁM
            x_p, y_p = config.VUNG_PAUSE['left'], config.VUNG_PAUSE['top']
            w_p, h_p = config.VUNG_PAUSE['width'], config.VUNG_PAUSE['height']
            vung_pause_crop = img_full[y_p:y_p+h_p, x_p:x_p+w_p]
            co_pause_thuong = vision.tim_toa_do_anh(vung_pause_crop, config.ANH_PAUSE, confidence=0.82)
            
            co_pause_xam = False
            if not co_pause_thuong:
                x_px, y_px = config.VUNG_PAUSE_XAM['left'], config.VUNG_PAUSE_XAM['top']
                w_px, h_px = config.VUNG_PAUSE_XAM['width'], config.VUNG_PAUSE_XAM['height']
                vung_pause_xam_crop = img_full[y_px:y_px+h_px, x_px:x_px+w_px]
                co_pause_xam = vision.tim_toa_do_anh(vung_pause_xam_crop, config.ANH_PAUSE_XAM, confidence=0.82)
                
            co_pause = co_pause_thuong or co_pause_xam
            
            if co_pause:
                # =======================================================
                # 🛡️ CƠ CHẾ ĐIỀU KHIỂN ANTI-BAN & CHỐNG AFK TRONG TRẬN
                # =======================================================
                if random.random() < 0.05:
                    print("👤 [ANTI-BAN] Nghỉ ngơi vài giây như người thật...")
                    tay_cam.cuong_che_buong_analog()
                    time.sleep(random.uniform(1.5, 3.0))
                    continue

                huong_chay = random.choices(["LEN", "LEN_TRAI", "LEN_PHAI", "TRAI", "PHAI"], weights=[40, 25, 25, 5, 5])[0]
                tay_cam.set_joystick(huong_chay)
                
                thoi_gian_chay = random.uniform(0.8, 2.5) 
                print(f"🏃 [CHỐNG AFK] Cầm bóng chạy hướng {huong_chay} trong {thoi_gian_chay:.1f}s")
                time.sleep(thoi_gian_chay)
                
                nut_hanh_dong = random.choices(["A", "B", "C", "Y", "KHONG"], weights=[20, 30, 15, 10, 25])[0] 
                if nut_hanh_dong != "KHONG":
                    print(f"⚽ [HÀNH ĐỘNG] Quyết định bấm nút: {nut_hanh_dong}")
                    tay_cam.tap_button(nut_hanh_dong)
                
                time.sleep(random.uniform(0.4, 0.9))
                continue

            # ==========================================================
            # TẦNG 4: TÌM TRẬN (NƠI GÁN "THÂN PHẬN" CHO TRẬN ĐẤU MỚI)
            # ==========================================================
            toa_do_live = vision.tim_toa_do_anh(img_full, config.ANH_CHE_DO_LIVE)
            if toa_do_live:
                print("🔍 [TÌM TRẬN] Vào DLS Live...")
                tay_cam.cuong_che_buong_analog()
                device.tap_khan_cap(toa_do_live[0], toa_do_live[1])
                time.sleep(random.uniform(2.5, 3.5)) 
                continue
            
            toa_do_play = vision.tim_toa_do_anh(img_full, config.ANH_TIM_TRAN_LIVE)
            if toa_do_play:
                # 🔥 FIX LỖI 3: Dời cục xúc xắc xuống đây. Cứ ấn nút Play là setup kịch bản mới!
                if che_do_chay == "live_mix":
                    current_match_mode = random.choices(["live_concede", "live_full"], weights=[0.7, 0.3])[0]
                    print(f"🎲 [RANDOM] Bắt đầu tìm đối thủ! Trận này Bot quyết định đá: {current_match_mode.upper()}")
                else:
                    current_match_mode = che_do_chay
                    
                print("⚔️ [TÌM TRẬN] Matchmaking...")
                tay_cam.cuong_che_buong_analog()
                device.tap_khan_cap(toa_do_play[0], toa_do_play[1])
                time.sleep(random.uniform(3.5, 5.0)) 
                continue

            time.sleep(0.5)

        except Exception as e:
            print(f"⚡ [BỎ QUA LỖI] Đã xảy ra lỗi vòng lặp: {e}. Bot đang tiếp tục...")
            time.sleep(1.0)
            continue

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[HỆ THỐNG] Đã ngắt thủ công.")
