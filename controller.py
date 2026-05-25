#controller.py
import time
import random
try:
    import win32gui
    import win32api
    import win32con
except ImportError:
    print("❌ Vui lòng cài đặt: pip install pywin32")

class DLSController:
    def __init__(self):
        print("⌨️ [HỆ THỐNG] Đang khởi tạo bộ điều khiển Win32API (Bàn phím ngầm)...")
        
        # Tên cửa sổ mặc định của BlueStacks 5. (Nếu bác dùng LDPlayer thì đổi thành "LDPlayer")
        self.window_title = "BlueStacks App Player"
        self.hwnd = win32gui.FindWindow(None, self.window_title)
        
        if not self.hwnd:
            print(f"❌ CẢNH BÁO: Không tìm thấy cửa sổ '{self.window_title}'!")
            print("💡 Hãy đảm bảo tên cửa sổ trên thanh tiêu đề giống hệt tên ở trên.")
        else:
            print(f"✅ Đã kết nối ngầm thành công tới HWND: {self.hwnd}")

        # BẢNG MÃ GÁN PHÍM (Map với Keymapping trên giả lập)
        self.key_map = {
            'LEN': 'W', 'XUONG': 'S', 'TRAI': 'A', 'PHAI': 'D',
            'LEN_TRAI': ['W', 'A'], 'LEN_PHAI': ['W', 'D'],
            'XUONG_TRAI': ['S', 'A'], 'XUONG_PHAI': ['S', 'D'],
            'A': 'K', # Sút (Gamepad B -> Keyboard K)
            'B': 'J', # Chuyền (Gamepad A -> Keyboard J)
            'C': 'L', # Bổng (Gamepad X -> Keyboard L)
            'Y': 'Y', # Tăng tốc, gọi kèm người
            'THAY_NGUOI': 'C'  # Change player
        }
        
        # Bộ nhớ lưu các phím ĐANG BỊ GIỮ (Để chống dính phím)
        self.current_keys = []

    def _press_key(self, key_char):
        """Hàm gửi tín hiệu NHẤN phím ngầm"""
        if not self.hwnd: return
        vk_code = ord(key_char.upper())
        win32api.PostMessage(self.hwnd, win32con.WM_KEYDOWN, vk_code, 0)

    def _release_key(self, key_char):
        """Hàm gửi tín hiệu NHẢ phím ngầm"""
        if not self.hwnd: return
        vk_code = ord(key_char.upper())
        win32api.PostMessage(self.hwnd, win32con.WM_KEYUP, vk_code, 0)

    def _send_key(self, key, msg):
        if not self.hwnd: return

        # MẸO: Ép cửa sổ "nhận tín hiệu" trước khi nhấn phím
        #win32gui.SendMessage(self.hwnd, win32con.WM_ACTIVATE, win32con.WA_ACTIVE, 0)
        
        vk_code = ord(key.upper())
        win32api.PostMessage(self.hwnd, msg, vk_code, 0)

    def thay_nguoi_nhanh(self):
        # Giả sử thay người là phím Y (bác tự map trên giả lập)
        self.tap_button('THAY_NGUOI')

    def set_joystick(self, huong):
        """Thay vì gạt cần, thuật toán này sẽ đè phím WASD tương ứng"""
        if not self.hwnd: return
        win32gui.SendMessage(self.hwnd, win32con.WM_ACTIVATE, win32con.WA_ACTIVE, 0)
        target_keys = self.key_map.get(huong, [])
        if isinstance(target_keys, str):
            target_keys = [target_keys]

        # 1. Nhả những phím đang bấm nhưng KHÔNG CẦN THIẾT cho hướng mới
        for k in self.current_keys:
            if k not in target_keys:
                self._release_key(k)

        # 2. Bấm những phím MỚI cần thiết cho hướng này
        for k in target_keys:
            if k not in self.current_keys:
                self._press_key(k)

        self.current_keys = target_keys

    def tap_button(self, nut):
        """Chạm nhả phím kỹ năng"""
        if not self.hwnd: return

        win32gui.SendMessage(self.hwnd, win32con.WM_ACTIVATE, win32con.WA_ACTIVE, 0)
        random_force_map = {
            'A' : (0.18, 0.25),
            'B' : (0.30, 0.50),
            'C' : (0.15, 0.30),
            'Y' : (0.40, 0.70)
        }

        target_key = self.key_map.get(nut)

        force_range = random_force_map.get(nut, (0.05, 0.1))

        if target_key:

            delay = random.uniform(force_range[0], force_range[1])

            #self._press_key(target_key)
            self._send_key(target_key, win32con.WM_KEYDOWN)
            time.sleep(delay) # Delay cực nhỏ để giả lập nhận diện cú bấm
            #self._release_key(target_key)
            self._send_key(target_key, win32con.WM_KEYUP)

            print(f"⚽ Hành động {nut} : {delay:.2f} giây")

    def cuong_che_buong_analog(self):
        """Nhả toàn bộ các phím WASD đang bị giữ"""
        for k in self.current_keys:
            self._release_key(k)
        self.current_keys = []