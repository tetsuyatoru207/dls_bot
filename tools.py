#tools.py
import customtkinter as ctk
import cv2
import numpy as np
import os
import re
import device
from PIL import Image

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

def ghi_vao_config(ten_bien, gia_tri, kieu="vung"):
    chuoi_ghi = ""
    if kieu == "vung":
        chuoi_ghi = f"{ten_bien} = {{\n    'left': {gia_tri[0]},\n    'top': {gia_tri[1]},\n    'width': {gia_tri[2]},\n    'height': {gia_tri[3]}\n}}"
    else:
        chuoi_ghi = f"{ten_bien} = ({gia_tri[0]}, {gia_tri[1]})"

    if not os.path.exists("config.py"):
        with open("config.py", "w", encoding="utf-8") as f:
            f.write(chuoi_ghi + "\n")
        return

    with open("config.py", "r", encoding="utf-8") as f:
        content = f.read()

    pattern = rf"^{ten_bien}\s*=\s*(?:\{{.*?\}}|\(.*?\))"
    if re.search(pattern, content, flags=re.MULTILINE | re.DOTALL):
        content = re.sub(pattern, chuoi_ghi, content, flags=re.MULTILINE | re.DOTALL)
    else:
        content += "\n" + chuoi_ghi + "\n"

    with open("config.py", "w", encoding="utf-8") as f:
        f.write(content)

class ToolsDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🛠️ STUDIO CẮT ẢNH & LẤY TỌA ĐỘ")
        # 🔥 ÉP GỌN CHIỀU CAO XUỐNG 660px ĐỂ VỪA MỌI MÀN HÌNH
                # --- ÉP CỬA SỔ LÊN TOP MÀN HÌNH ---
        window_width = 740
        window_height = 680
        screen_width = self.winfo_screenwidth()
        
        # Căn giữa theo chiều ngang (X), và ép sát mép trên cùng (Y = 10)
        x_cordinate = int((screen_width / 2) - (window_width / 2))
        y_cordinate = 10 
        
        self.geometry(f"{window_width}x{window_height}+{x_cordinate}+{y_cordinate}")  
        self.resizable(True, True)
        
        self.crop_data = None
        self.kieu_du_lieu = None 
        self.crop_img = None
        self.current_preview_img = None 

        # ==========================================
        # CARD 1: CHỤP ẢNH & XỬ LÝ (Gọt bớt Padding)
        # ==========================================
        self.frame_1 = ctk.CTkFrame(self, corner_radius=10, fg_color="#2b2b2b")
        self.frame_1.pack(pady=(10, 5), padx=15, fill="x")
        
        self.lbl_step1 = ctk.CTkLabel(self.frame_1, text="BƯỚC 1: LẤY DỮ LIỆU TỪ GAME", font=ctk.CTkFont(weight="bold", size=13), text_color="#3498db")
        self.lbl_step1.pack(pady=(5, 0))
        
        self.lbl_desc = ctk.CTkLabel(self.frame_1, text="Cuộn để Zoom | Chuột Phải để di chuyển ảnh", font=ctk.CTkFont(size=11, slant="italic"), text_color="#7f8c8d")
        self.lbl_desc.pack(pady=(0, 5))

        self.btn_capture = ctk.CTkButton(self.frame_1, text="📸 CHỤP MÀN HÌNH & CHỌN VÙNG", height=35, fg_color="#2980b9", hover_color="#1f6391", font=ctk.CTkFont(weight="bold"), command=self.thuc_hien_cat_anh)
        self.btn_capture.pack(pady=(0, 10), padx=15, fill="x")

        # ==========================================
        # CARD 2: KẾT QUẢ VÀ ẢNH DEMO (Thu gọn)
        # ==========================================
        self.frame_result = ctk.CTkFrame(self, corner_radius=10, fg_color="#2b2b2b")
        self.frame_result.pack(pady=5, padx=15, fill="x")

        self.lbl_result = ctk.CTkLabel(self.frame_result, text="Chưa có dữ liệu. Hãy bấm Chụp ảnh!", text_color="#f39c12", font=ctk.CTkFont(family="Consolas", size=12, weight="bold"))
        self.lbl_result.pack(pady=(10, 5))

        # 🔥 GIẢM CHIỀU CAO ẢNH DEMO
        self.lbl_img_preview = ctk.CTkLabel(self.frame_result, text="[Ảnh Demo]", text_color="#7f8c8d", width=200, height=60, fg_color="#1a1a1a", corner_radius=5)
        self.lbl_img_preview.pack(pady=(0, 5))

        # 🔥 GIẢM CHIỀU CAO KHUNG CODE XUỐNG 85px
        self.txt_code_output = ctk.CTkTextbox(self.frame_result, height=85, font=ctk.CTkFont(family="Consolas", size=12), text_color="#2ecc71", fg_color="#1a1a1a")
        self.txt_code_output.pack(pady=(0, 10), padx=15, fill="x")
        self.txt_code_output.insert("1.0", "# Code Python sẽ tự sinh ở đây\n# Bạn có thể copy thủ công!")

        # ==========================================
        # CARD 3: CẤU HÌNH & LƯU TRỮ
        # ==========================================
        self.frame_save = ctk.CTkFrame(self, corner_radius=10, fg_color="#2b2b2b")
        self.frame_save.pack(pady=5, padx=15, fill="both", expand=True)

        self.lbl_step2 = ctk.CTkLabel(self.frame_save, text="BƯỚC 2: CẤU HÌNH LƯU TRỮ", font=ctk.CTkFont(weight="bold", size=13), text_color="#3498db")
        self.lbl_step2.pack(pady=(5, 5))

        self.frame_var = ctk.CTkFrame(self.frame_save, fg_color="transparent")
        self.frame_var.pack(fill="x", padx=10, pady=2)
        
        self.chk_config_var = ctk.BooleanVar(value=False) 
        self.chk_config = ctk.CTkCheckBox(self.frame_var, text="Lưu Config", variable=self.chk_config_var, width=90)
        self.chk_config.pack(side="left")
        
        self.entry_var = ctk.CTkEntry(self.frame_var, width=190, placeholder_text="Ví dụ: VUNG_TEST")
        self.entry_var.pack(side="right")
        self.entry_var.bind("<KeyRelease>", self.on_var_name_change)

        self.frame_img = ctk.CTkFrame(self.frame_save, fg_color="transparent")
        self.frame_img.pack(fill="x", padx=10, pady=(2, 5))
        
        self.chk_img_var = ctk.BooleanVar(value=True)
        self.chk_img = ctk.CTkCheckBox(self.frame_img, text="Lưu Ảnh", variable=self.chk_img_var, command=self.toggle_img_entry, width=90)
        self.chk_img.pack(side="left")
        
        self.entry_img_name = ctk.CTkEntry(self.frame_img, width=190, placeholder_text="Tên file ảnh (vd: test)")
        self.entry_img_name.pack(side="right")
        self.entry_img_name.bind("<KeyRelease>", self.cap_nhat_code_live)

        self.btn_save = ctk.CTkButton(self.frame_save, text="💾 XÁC NHẬN LƯU VÀO HỆ THỐNG", height=35, fg_color="#27ae60", hover_color="#1e8449", font=ctk.CTkFont(weight="bold", size=12), state="disabled", command=self.xu_ly_luu)
        self.btn_save.pack(pady=(5, 10), padx=15, fill="x")

        # ==========================================
        # TRẠNG THÁI
        # ==========================================
        self.lbl_status = ctk.CTkLabel(self, text="Sẵn sàng hoạt động.", font=ctk.CTkFont(size=12))
        self.lbl_status.pack(side="bottom", pady=(0, 5))

    def on_var_name_change(self, event=None):
        if self.kieu_du_lieu == "vung" and self.chk_img_var.get():
            ten_bien = self.entry_var.get().strip()
            ten_bien_upper = ten_bien.upper().replace(" ", "_")
            
            if ten_bien_upper.startswith("VUNG_"):
                ten_anh_tu_dong = ten_bien_upper.replace("VUNG_", "", 1).lower()
                self.entry_img_name.delete(0, 'end')
                self.entry_img_name.insert(0, ten_anh_tu_dong)
            elif ten_bien_upper.startswith("ANH_"):
                ten_anh_tu_dong = ten_bien_upper.replace("ANH_", "", 1).lower()
                self.entry_img_name.delete(0, 'end')
                self.entry_img_name.insert(0, ten_anh_tu_dong)
                
        self.cap_nhat_code_live()

    def cap_nhat_code_live(self, event=None):
        if self.crop_data is None: return
        
        ten_bien = self.entry_var.get().strip().upper().replace(" ", "_")
        if not ten_bien:
            ten_bien = "TEN_BIEN_CUA_BAN"
            
        chuoi = ""
        
        if self.kieu_du_lieu == "vung":
            chuoi += f"{ten_bien} = {{\n    'left': {self.crop_data[0]},\n    'top': {self.crop_data[1]},\n    'width': {self.crop_data[2]},\n    'height': {self.crop_data[3]}\n}}"
        else:
            chuoi += f"{ten_bien} = ({self.crop_data[0]}, {self.crop_data[1]})"

        if self.kieu_du_lieu == "vung" and self.chk_img_var.get():
            ten_anh = self.entry_img_name.get().strip().lower().replace(" ", "_")
            if not ten_anh or ten_anh == "anh_mau_": 
                ten_anh = "ten_file_anh.png"
            if not ten_anh.endswith(".png"): 
                ten_anh += ".png"
                
            if ten_bien.startswith("VUNG_"):
                ten_bien_anh = ten_bien.replace("VUNG_", "ANH_", 1)
            else:
                ten_bien_anh = f"ANH_{ten_bien}" if ten_bien != "TEN_BIEN_CUA_BAN" else "ANH_CUA_BAN"
                
            chuoi += f"\n{ten_bien_anh} = 'assets/{ten_anh}'"
            
        self.txt_code_output.delete("1.0", "end")
        self.txt_code_output.insert("end", chuoi)

    def toggle_img_entry(self):
        if self.chk_img_var.get():
            self.entry_img_name.configure(state="normal")
        else:
            self.entry_img_name.configure(state="disabled")
        self.cap_nhat_code_live()

    def thuc_hien_cat_anh(self):
        self.lbl_status.configure(text="⏳ Đang kết nối ADB chụp màn hình...", text_color="white")
        self.update() 

        img = device.take_screenshot()
        if img is None:
            self.lbl_status.configure(text="❌ Lỗi: Không thể chụp màn hình. Hãy kiểm tra ADB!", text_color="#e74c3c")
            return

        self.withdraw() 
        
        h_orig, w_orig = img.shape[:2]
        window_name = "Studio Cat Anh Chuyen Nghiep"
        cv2.namedWindow(window_name, cv2.WINDOW_AUTOSIZE)

        state = {
            'scale': 1.0, 
            'cam_x': 0.0, 'cam_y': 0.0,
            'drawing': False, 'panning': False,
            'ix': -1.0, 'iy': -1.0, 
            'cx': -1.0, 'cy': -1.0, 
            'pan_sx': -1, 'pan_sy': -1,
            'pan_start_cam_x': 0.0, 'pan_start_cam_y': 0.0,
            'roi': (0, 0, 0, 0)
        }

        def mouse_callback(event, x, y, flags, param):
            ox = state['cam_x'] + x / state['scale']
            oy = state['cam_y'] + y / state['scale']

            if event == cv2.EVENT_MOUSEWHEEL:
                if flags > 0: state['scale'] += 0.2
                else: state['scale'] -= 0.2
                state['scale'] = max(1.0, min(state['scale'], 5.0))

                state['cam_x'] = ox - x / state['scale']
                state['cam_y'] = oy - y / state['scale']

                max_cam_x = max(0, w_orig - w_orig / state['scale'])
                max_cam_y = max(0, h_orig - h_orig / state['scale'])
                state['cam_x'] = max(0.0, min(state['cam_x'], max_cam_x))
                state['cam_y'] = max(0.0, min(state['cam_y'], max_cam_y))

            elif event == cv2.EVENT_RBUTTONDOWN:
                state['panning'] = True
                state['pan_sx'], state['pan_sy'] = x, y
                state['pan_start_cam_x'] = state['cam_x']
                state['pan_start_cam_y'] = state['cam_y']

            elif event == cv2.EVENT_MOUSEMOVE:
                if state['panning']:
                    dx = (x - state['pan_sx']) / state['scale']
                    dy = (y - state['pan_sy']) / state['scale']
                    state['cam_x'] = state['pan_start_cam_x'] - dx
                    state['cam_y'] = state['pan_start_cam_y'] - dy

                    max_cam_x = max(0, w_orig - w_orig / state['scale'])
                    max_cam_y = max(0, h_orig - h_orig / state['scale'])
                    state['cam_x'] = max(0.0, min(state['cam_x'], max_cam_x))
                    state['cam_y'] = max(0.0, min(state['cam_y'], max_cam_y))

                if state['drawing']:
                    state['cx'], state['cy'] = ox, oy

            elif event == cv2.EVENT_RBUTTONUP:
                state['panning'] = False

            elif event == cv2.EVENT_LBUTTONDOWN:
                if y < h_orig: 
                    state['drawing'] = True
                    state['ix'], state['iy'] = ox, oy
                    state['cx'], state['cy'] = ox, oy

            elif event == cv2.EVENT_LBUTTONUP:
                if state['drawing']:
                    state['drawing'] = False
                    state['cx'], state['cy'] = ox, oy
                    x1, x2 = min(state['ix'], state['cx']), max(state['ix'], state['cx'])
                    y1, y2 = min(state['iy'], state['cy']), max(state['iy'], state['cy'])
                    state['roi'] = (int(x1), int(y1), int(x2-x1), int(y2-y1))

        cv2.setMouseCallback(window_name, mouse_callback)

        while True:
            s = state['scale']
            cx, cy = state['cam_x'], state['cam_y']
            canvas = np.zeros((h_orig + 40, w_orig, 3), dtype=np.uint8)

            y_start = max(0, int(cy))
            y_end = min(h_orig, int(cy + h_orig/s) + 1)
            x_start = max(0, int(cx))
            x_end = min(w_orig, int(cx + w_orig/s) + 1)

            if y_end > y_start and x_end > x_start:
                crop = img[y_start:y_end, x_start:x_end]
                display = cv2.resize(crop, (0,0), fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
                
                paste_x = max(0, int((x_start - cx) * s))
                paste_y = max(0, int((y_start - cy) * s))
                
                dh, dw = display.shape[:2]
                ch = min(dh, h_orig - paste_y)
                cw = min(dw, w_orig - paste_x)
                
                canvas[paste_y:paste_y+ch, paste_x:paste_x+cw] = display[:ch, :cw]

            def to_screen(ox, oy):
                return int((ox - cx) * s), int((oy - cy) * s)

            if state['drawing']:
                sx1, sy1 = to_screen(state['ix'], state['iy'])
                sx2, sy2 = to_screen(state['cx'], state['cy'])
                cv2.rectangle(canvas, (sx1, sy1), (sx2, sy2), (0, 255, 0), 2)
            elif state['roi'][2] > 0 or state['roi'][3] > 0:
                rx, ry, rw, rh = state['roi']
                sx1, sy1 = to_screen(rx, ry)
                sx2, sy2 = to_screen(rx + rw, ry + rh)
                cv2.rectangle(canvas, (sx1, sy1), (sx2, sy2), (0, 255, 0), 2)
            elif not state['drawing'] and state['ix'] != -1 and int(state['ix']) == int(state['cx']) and int(state['iy']) == int(state['cy']):
                sx, sy = to_screen(state['ix'], state['iy'])
                cv2.circle(canvas, (sx, sy), 4, (0, 0, 255), -1)

            # 🔥 CẬP NHẬT HƯỚNG DẪN: THÊM NÚT ENTER
            cv2.putText(canvas, f"Zoom: {s:.1f}x | CUON: Thu phong | KEO: Chon vung | ENTER hoac SPACE: Luu", 
                        (15, h_orig + 26), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            cv2.imshow(window_name, canvas)
            key = cv2.waitKey(20) & 0xFF
            
            # 🔥 SỰ KIỆN LƯU: NHẬN CẢ SPACE (32) VÀ ENTER (13)
            if key == ord(' ') or key == 13: 
                if not state['drawing'] and int(state['ix']) == int(state['cx']) and int(state['iy']) == int(state['cy']) and state['ix'] != -1:
                    state['roi'] = (int(state['ix']), int(state['iy']), 0, 0)
                break
            elif key == 27: 
                state['roi'] = (0, 0, 0, 0)
                state['ix'] = -1.0
                break
                
        cv2.destroyWindow(window_name)
        self.deiconify() 

        roi = state['roi']
        if roi == (0, 0, 0, 0) and state['ix'] == -1:
            self.lbl_status.configure(text="⚠️ Đã hủy thao tác cắt ảnh.", text_color="#f39c12")
            return

        x, y, w, h = roi
        self.entry_var.delete(0, 'end')
        self.entry_img_name.delete(0, 'end')

        try:
            if w <= 2 and h <= 2:
                self.kieu_du_lieu = "diem"
                self.crop_data = (x, y)
                self.lbl_result.configure(text=f"📍 ĐIỂM: X = {x} | Y = {y}", text_color="#3498db")
                self.entry_var.insert(0, "TOA_DO_")
                self.chk_img_var.set(False)
                self.chk_img.configure(state="disabled")
                self.entry_img_name.configure(state="disabled")
                
                y1, y2 = max(0, y-30), min(img.shape[0], y+30)
                x1, x2 = max(0, x-30), min(img.shape[1], x+30)
                crop_bgr = img[y1:y2, x1:x2].copy()
                cv2.line(crop_bgr, (30, 20), (30, 40), (0,0,255), 2)
                cv2.line(crop_bgr, (20, 30), (40, 30), (0,0,255), 2)
                pil_img = Image.fromarray(cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB))
            else:
                self.kieu_du_lieu = "vung"
                self.crop_data = (x, y, w, h)
                self.crop_img = img[y:y+h, x:x+w]
                self.lbl_result.configure(text=f"🟩 VÙNG: X={x}, Y={y} | W={w}, H={h}", text_color="#2ecc71")
                self.entry_var.insert(0, "VUNG_")
                self.chk_img.configure(state="normal")
                self.chk_img_var.set(True)
                self.entry_img_name.configure(state="normal")
                self.entry_img_name.insert(0, "anh_mau_")
                pil_img = Image.fromarray(cv2.cvtColor(self.crop_img, cv2.COLOR_BGR2RGB))

            img_w, img_h = pil_img.size
            max_w, max_h = 300, 60 # Thu nhỏ khung Demo cho gọn
            ratio = min(max_w/img_w, max_h/img_h)
            new_size = (int(img_w * ratio), int(img_h * ratio)) if ratio < 1 else (img_w, img_h)
            
            self.current_preview_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=new_size)
            self.lbl_img_preview.configure(image=self.current_preview_img, text="", fg_color="transparent")
        except Exception as e:
            print("Lỗi tạo ảnh preview:", e)

        self.cap_nhat_code_live()

        self.btn_save.configure(state="normal")
        self.lbl_status.configure(text="✅ Lấy dữ liệu thành công. Sửa Tên Biến để nhận Code Python!", text_color="#2ecc71")

    def xu_ly_luu(self):
        thong_bao = ""
        
        if self.chk_config_var.get():
            ten_bien = self.entry_var.get().strip().upper().replace(" ", "_")
            if ten_bien and ten_bien not in ["TOA_DO_", "VUNG_"]:
                ghi_vao_config(ten_bien, self.crop_data, self.kieu_du_lieu)
                thong_bao += f"✅ Đã lưu biến {ten_bien} vào config.py\n"
            else:
                self.lbl_status.configure(text="❌ Lỗi: Bạn chưa nhập tên biến hợp lệ!", text_color="#e74c3c")
                return

        if self.kieu_du_lieu == "vung" and self.chk_img_var.get():
            ten_anh = self.entry_img_name.get().strip().lower().replace(" ", "_")
            if ten_anh and ten_anh != "anh_mau_":
                if not ten_anh.endswith(".png"): ten_anh += ".png"
                os.makedirs("assets", exist_ok=True)
                filepath = os.path.join("assets", ten_anh)
                cv2.imwrite(filepath, self.crop_img)
                thong_bao += f"🖼️ Đã lưu ảnh: {filepath}"
            else:
                self.lbl_status.configure(text="❌ Lỗi: Bạn chưa nhập tên file ảnh hợp lệ!", text_color="#e74c3c")
                return

        if thong_bao == "":
            thong_bao = "⚠️ Hoàn tất! (Chỉ xuất code, không lưu file)"
            self.lbl_status.configure(text=thong_bao, text_color="#f39c12")
        else:
            self.lbl_status.configure(text=thong_bao, text_color="#2ecc71")
            self.btn_save.configure(state="disabled") 

if __name__ == "__main__":
    app = ToolsDashboard()
    app.mainloop()