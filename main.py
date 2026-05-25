#main.py(dashboard.py)
import sys, io, os, re, time, threading, subprocess
import customtkinter as ctk
from tkinter import filedialog

CREATE_NO_WINDOW = 0x08000000

# Fix ép kiểu font utf-8
if sys.stdout and hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', write_through=True)
if sys.stderr and hasattr(sys.stderr, 'buffer'):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', write_through=True)

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class MasterDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()                
        self.title("DLS BOT (BLUESTACKS EDITION)")
        
        # --- ÉP CỬA SỔ LÊN TOP MÀN HÌNH ---
        window_width = 760 # Nới rộng một chút để chứa các nút mới
        window_height = 680
        screen_width = self.winfo_screenwidth()
        
        # Căn giữa theo chiều ngang (X), và ép sát mép trên cùng (Y = 10)
        x_cordinate = int((screen_width / 2) - (window_width / 2))
        y_cordinate = 10 
        
        self.geometry(f"{window_width}x{window_height}+{x_cordinate}+{y_cordinate}") 
 
        self.resizable(True, True)
        
        self.bot_process = None 
        self.tools_process = None 
        self.is_logging_paused = False # Biến trạng thái dừng log

        self.init_config_values()

        self.lbl_title = ctk.CTkLabel(self, text="BẢNG ĐIỀU KHIỂN DLS RANDOM EDITION", font=ctk.CTkFont(size=22, weight="bold"))
        self.lbl_title.pack(pady=(10, 5))

        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(padx=20, pady=(0, 15), fill="both", expand=True)
        
        self.tab_main = self.tabview.add("🎮 Điều khiển Bot")
        self.tab_tools = self.tabview.add("🛠️ Tiện ích (Tools)")

        # --- TAB 1: ĐIỀU KHIỂN BOT ---
        self.frame_path = ctk.CTkFrame(self.tab_main)
        self.frame_path.pack(pady=5, padx=10, fill="x")
        
        self.lbl_bs_path = ctk.CTkLabel(self.frame_path, text="Đường dẫn Giả lập:", font=ctk.CTkFont(weight="bold"))
        self.lbl_bs_path.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.entry_bs_path = ctk.CTkEntry(self.frame_path, width=370)
        self.entry_bs_path.grid(row=0, column=1, padx=5)
        self.entry_bs_path.insert(0, self.default_bs)
        self.btn_browse_bs = ctk.CTkButton(self.frame_path, text="📁 Chọn File", width=90, fg_color="#6c757d", hover_color="#5a6268", command=self.chon_file_bs)
        self.btn_browse_bs.grid(row=0, column=2, padx=5)

        # --- KHUNG LỰA CHỌN GIẢ LẬP ---
        self.frame_setup = ctk.CTkFrame(self.tab_main)
        self.frame_setup.pack(pady=5, padx=10, fill="x")
        
        self.lbl_emu_type = ctk.CTkLabel(self.frame_setup, text="Chọn Giả Lập:", font=ctk.CTkFont(weight="bold"))
        self.lbl_emu_type.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        
        self.emu_var = ctk.StringVar(value="BlueStacks")
        self.radio_bs = ctk.CTkRadioButton(self.frame_setup, text="BlueStacks", variable=self.emu_var, value="BlueStacks")
        self.radio_bs.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        self.btn_launch_bs = ctk.CTkButton(self.frame_setup, text="1. Mở Giả Lập", width=140, fg_color="#2980b9", hover_color="#3498db", command=self.launch_bs, font=ctk.CTkFont(weight="bold"))
        self.btn_launch_bs.grid(row=1, column=0, padx=10, pady=10)

        self.frame_adb_connect = ctk.CTkFrame(self.frame_setup, fg_color="transparent")
        self.frame_adb_connect.grid(row=1, column=1, columnspan=2, padx=5, pady=10, sticky="ew")
        
        self.lbl_idx_text = ctk.CTkLabel(self.frame_adb_connect, text="Máy số:")
        self.lbl_idx_text.pack(side="left", padx=2)
        self.entry_instance_idx = ctk.CTkEntry(self.frame_adb_connect, width=35, justify="center")
        self.entry_instance_idx.pack(side="left", padx=2)
        self.entry_instance_idx.insert(0, "0")
        
        self.btn_connect_now = ctk.CTkButton(self.frame_adb_connect, text="2. Kết Nối ADB", width=120, fg_color="#27ae60", hover_color="#2ecc71", command=self.xu_ly_tinh_port_thread, font=ctk.CTkFont(weight="bold"))
        self.btn_connect_now.pack(side="left", padx=10)

        self.btn_disconnect_adb = ctk.CTkButton(self.frame_adb_connect, text="✂ Ngắt kết nối", width=100, fg_color="#c0392b", hover_color="#922b21", command=self.disconnect_adb)
        self.btn_disconnect_adb.pack(side="left", padx=5)

        # --- ĐIỀU KHIỂN KỊCH BẢN ---
        self.frame_current_ip = ctk.CTkFrame(self.tab_main, fg_color="transparent")
        self.frame_current_ip.pack(pady=2, padx=10, fill="x")
        self.lbl_current_target = ctk.CTkLabel(self.frame_current_ip, text=f"🎯 IP: {self.default_ip} | 🔌 ADB: Nội bộ", font=ctk.CTkFont(family="Consolas", size=13, weight="bold"), text_color="#ffc107")
        self.lbl_current_target.pack(anchor="w", padx=10)

        self.frame_mode = ctk.CTkFrame(self.tab_main)
        self.frame_mode.pack(pady=5, padx=10, fill="x")
        
        self.mode_var = ctk.StringVar(value="live_concede")
        ctk.CTkRadioButton(self.frame_mode, text="Hạ Tier", variable=self.mode_var, value="live_concede", command=self.change_mode_live).pack(side="left", padx=10, pady=10)
        ctk.CTkRadioButton(self.frame_mode, text="Full Trận", variable=self.mode_var, value="live_full", command=self.change_mode_live).pack(side="left", padx=10)
        ctk.CTkRadioButton(self.frame_mode, text="Random", variable=self.mode_var, value="live_mix", command=self.change_mode_live).pack(side="left", padx=10)

        # Nhãn hiển thị trạng thái đang chạy thực tế
        self.lbl_active_state = ctk.CTkLabel(self.frame_mode, text="Trạng thái: Đang chờ...", font=ctk.CTkFont(weight="bold"), text_color="#17a2b8")
        self.lbl_active_state.pack(side="right", padx=15)

        # --- NÚT BẮT ĐẦU / DỪNG BOT ---
        self.frame_controls = ctk.CTkFrame(self.tab_main, fg_color="transparent")
        self.frame_controls.pack(pady=5, padx=10, fill="x")
        self.btn_start = ctk.CTkButton(self.frame_controls, text="▶ BẮT ĐẦU BOT DLS", height=45, fg_color="#28a745", hover_color="#218838", font=ctk.CTkFont(weight="bold"), command=self.start_bot)
        self.btn_start.pack(side="left", expand=True, fill="x", padx=(0, 5))
        self.btn_stop = ctk.CTkButton(self.frame_controls, text="⏹ DỪNG BOT", height=45, fg_color="#dc3545", hover_color="#c82333", font=ctk.CTkFont(weight="bold"), command=self.stop_bot, state="disabled")
        self.btn_stop.pack(side="left", expand=True, fill="x", padx=(5, 0))

        # --- LOG CONSOLE ---
        self.frame_log_header = ctk.CTkFrame(self.tab_main, fg_color="transparent")
        self.frame_log_header.pack(fill="x", padx=10, pady=(5, 0))
        self.lbl_log_title = ctk.CTkLabel(self.frame_log_header, text="Nhật ký hoạt động (Log):", font=ctk.CTkFont(weight="bold"))
        self.lbl_log_title.pack(side="left")
        
        self.btn_clear_log = ctk.CTkButton(self.frame_log_header, text="🗑️ Xóa Log", width=80, height=24, fg_color="#6c757d", hover_color="#5a6268", command=self.clear_log)
        self.btn_clear_log.pack(side="right")
        
        # Nút dừng/tiếp tục log
        self.btn_toggle_log = ctk.CTkButton(self.frame_log_header, text="⏸️ Dừng Log", width=90, height=24, fg_color="#e67e22", hover_color="#d35400", command=self.toggle_log)
        self.btn_toggle_log.pack(side="right", padx=(0, 10))

        self.txt_log = ctk.CTkTextbox(self.tab_main, height=140, font=ctk.CTkFont(family="Consolas", size=12))
        self.txt_log.pack(fill="both", expand=True, padx=10, pady=(2, 10))
        self.log("✅ Giao diện đã sẵn sàng. Bạn chỉ cần ấn BẮT ĐẦU BOT, hệ thống sẽ lo từ A-Z!", force=True)

        self.change_mode_live()

        # --- TAB 2: TIỆN ÍCH & CONFIG ---
        self.lbl_tools_title = ctk.CTkLabel(self.tab_tools, text="⚙️ CÔNG CỤ NÂNG CAO", font=ctk.CTkFont(size=16, weight="bold"))
        self.lbl_tools_title.pack(pady=(20, 10))
        
        # Nhóm nút Tools Cắt ảnh
        self.frame_tools_btn = ctk.CTkFrame(self.tab_tools, fg_color="transparent")
        self.frame_tools_btn.pack(pady=10, fill="x", padx=40)
        self.btn_start_tools = ctk.CTkButton(self.frame_tools_btn, text="✂ BẬT TOOLS CẮT ẢNH", height=45, fg_color="#8e44ad", hover_color="#9b59b6", command=self.start_tools)
        self.btn_start_tools.pack(side="left", expand=True, fill="x", padx=(0, 10))
        self.btn_stop_tools = ctk.CTkButton(self.frame_tools_btn, text="⏹ TẮT TOOLS", height=45, fg_color="#c0392b", hover_color="#e74c3c", command=self.stop_tools, state="disabled")
        self.btn_stop_tools.pack(side="left", expand=True, fill="x", padx=(10, 0))

        # Đường gạch ngang phân cách
        ctk.CTkFrame(self.tab_tools, height=2, fg_color="#444").pack(fill="x", padx=40, pady=20)

        # Nút gọi VSCode
        self.lbl_vscode_title = ctk.CTkLabel(self.tab_tools, text="📝 CHỈNH SỬA MÃ NGUỒN", font=ctk.CTkFont(size=14, weight="bold"))
        self.lbl_vscode_title.pack(pady=(0, 10))
        self.frame_vscode_btn = ctk.CTkFrame(self.tab_tools, fg_color="transparent")
        self.frame_vscode_btn.pack(pady=5, fill="x", padx=40)
        self.btn_vscode = ctk.CTkButton(self.frame_vscode_btn, text="🚀 MỞ THƯ MỤC SOURCE CODE BẰNG VSCODE", height=45, fg_color="#2980b9", hover_color="#1f6391", font=ctk.CTkFont(weight="bold"), command=self.mo_config_vscode)
        self.btn_vscode.pack(fill="x", expand=True)

    def toggle_log(self):
        """Bật/tắt việc cập nhật log hiển thị lên giao diện"""
        self.is_logging_paused = not self.is_logging_paused
        if self.is_logging_paused:
            self.btn_toggle_log.configure(text="▶️ Tiếp tục Log", fg_color="#27ae60", hover_color="#2ecc71")
        else:
            self.btn_toggle_log.configure(text="⏸️ Dừng Log", fg_color="#e67e22", hover_color="#d35400")
            self.log("▶️ Đã tiếp tục ghi log...", force=True)

    def mo_config_vscode(self):
        """Mở toàn bộ thư mục source code thay vì chỉ mở config.py"""
        try:
            # Gọi lệnh 'code .' mở thư mục hiện hành trong VSCode
            subprocess.Popen("code .", shell=True)
            self.log("✅ Đã gọi Visual Studio Code mở thư mục Source Code", force=True)
        except Exception:
            try:
                # Fallback: Nếu không có VSCode, mở thư mục bằng Explorer
                subprocess.Popen(r'explorer .')
                self.log("⚠️ Không tìm thấy VSCode, đã mở bằng File Explorer.", force=True)
            except:
                self.log("❌ Lỗi: Không thể mở thư mục.", force=True)

    def get_internal_adb_path(self):
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_path, "adb", "adb.exe")

    def change_mode_live(self):
        mode = self.mode_var.get()
        try:
            with open("current_mode.txt", "w", encoding="utf-8") as f:
                f.write(mode)
            if self.bot_process:
                self.log(f"🔄 Đã phát tín hiệu chuyển kịch bản sang: {mode.upper()}", force=True)
        except: pass
        
        # Cập nhật hiển thị Trạng thái (Ghim tĩnh với chế độ thường, đánh dấu với Random)
        if mode == "live_concede":
            self.lbl_active_state.configure(text="Trạng thái: 📌 HẠ TIER", text_color="#dc3545")
        elif mode == "live_full":
            self.lbl_active_state.configure(text="Trạng thái: 📌 FULL TRẬN", text_color="#28a745")
        elif mode == "live_mix":
            self.lbl_active_state.configure(text="Trạng thái: 🎲 RANDOM", text_color="#ffc107")

    def init_config_values(self):
        self.default_bs = r"C:\Program Files\BlueStacks_nxt\HD-Player.exe"
        self.default_ip = "127.0.0.1:5555"
        self.adb_path = self.get_internal_adb_path()
        
        if os.path.exists("config.py"):
            try:
                with open("config.py", "r", encoding="utf-8") as f: content = f.read()
                escaped_path = self.adb_path.replace('\\', '\\\\')
                if "ADB_PATH" in content:
                    content = re.sub(r"^[ \t]*ADB_PATH[ \t]*=.*$", f'ADB_PATH = r"{self.adb_path}"', content, flags=re.MULTILINE)
                else:
                    content += f'\nADB_PATH = r"{self.adb_path}"\n'
                with open("config.py", "w", encoding="utf-8") as f: f.write(content)
            except: pass

        if os.path.exists("config.py"):
            try:
                import config, importlib
                importlib.reload(config)
                self.default_bs = getattr(config, "BLUESTACKS_PATH", self.default_bs) 
                self.default_ip = getattr(config, "DEVICE_IP", self.default_ip)
            except: pass

    def log(self, message, force=False):
        """Nếu is_logging_paused = True thì bỏ qua không in, trừ khi là tin nhắn hệ thống bắt buộc (force=True)"""
        if self.is_logging_paused and not force:
            return
        self.txt_log.insert("end", f"> {message}\n")
        self.txt_log.see("end")

    def clear_log(self):
        self.txt_log.delete("1.0", "end")
        self.log("✅ Đã dọn dẹp nhật ký!", force=True)

    def launch_bs(self):
        path_gialap = os.path.normpath(self.entry_bs_path.get().strip())
        if os.path.exists(path_gialap):
            self.log(f"📱 Đang mở giả lập BlueStacks...", force=True)
            subprocess.Popen([path_gialap])

    def chon_file_bs(self):
        file_selected = filedialog.askopenfilename(title="Chọn tệp HD-Player.exe", filetypes=[("Exe", "*.exe")])
        if file_selected:
            self.entry_bs_path.delete(0, 'end')
            self.entry_bs_path.insert(0, os.path.normpath(file_selected))

    def doc_log_tu_bot(self):
        if self.bot_process and self.bot_process.stdout:
            for line in iter(self.bot_process.stdout.readline, ''):
                if line:
                    clean_line = line.strip()
                    self.after(0, self.log, clean_line)
                    
                    # Tự động bắt từ khóa để cập nhật UI nếu đang ở chế độ Random
                    if self.mode_var.get() == "live_mix":
                        upper_line = clean_line.upper()
                        # Kiểm tra các keyword phổ biến bot có thể sinh ra khi chuyển đổi
                        if "HẠ TIER" in upper_line or "CONCEDE" in upper_line:
                            self.after(0, lambda: self.lbl_active_state.configure(text="Trạng thái: 🎲 HẠ TIER", text_color="#e74c3c"))
                        elif "FULL TRẬN" in upper_line or "LIVE_FULL" in upper_line:
                            self.after(0, lambda: self.lbl_active_state.configure(text="Trạng thái: 🎲 FULL TRẬN", text_color="#2ecc71"))

            if self.bot_process: self.bot_process.wait()
            self.bot_process = None
            self.after(0, lambda: self.btn_start.configure(state="normal", text="▶ BẮT ĐẦU BOT DLS"))
            self.after(0, lambda: self.btn_stop.configure(state="disabled"))

    def start_bot(self):
        if self.bot_process is not None: return
        self.btn_start.configure(state="disabled", text="ĐANG CHUẨN BỊ ADB...")
        threading.Thread(target=self._start_bot_thread, daemon=True).start()

    def _start_bot_thread(self):
        self.log("🔄 Đang tự động kết nối ADB trước khi chạy Bot...", force=True)
        ket_noi_thanh_cong = self._logic_xu_ly_tinh_port()
        
        if not ket_noi_thanh_cong:
            self.after(0, lambda: self.log("❌ Không thể khởi động Bot do lỗi kết nối ADB!", force=True))
            self.after(0, lambda: self.btn_start.configure(state="normal", text="▶ BẮT ĐẦU BOT DLS"))
            return

        self.change_mode_live()
        che_do = self.mode_var.get()
        self.after(0, lambda: self.log(f"🚀 KHỞI CHẠY BOT DLS -> Kịch bản: {che_do.upper()}", force=True))
        self.after(0, lambda: self.btn_start.configure(text="BOT ĐANG HOẠT ĐỘNG..."))
        self.after(0, lambda: self.btn_stop.configure(state="normal"))

        my_env = os.environ.copy()
        my_env["BOT_MODE"] = che_do 
        my_env["PYTHONUNBUFFERED"] = "1" 
        my_env["PYTHONIOENCODING"] = "utf-8" 

        if getattr(sys, 'frozen', False):
            bot_cmd = ["bot_live.exe"]
            c_flags = 0x08000000 
        else:
            bot_cmd = ["python", "-X", "utf8", "bot_live.py"]
            c_flags = 0

        try:
            self.bot_process = subprocess.Popen(bot_cmd, env=my_env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', creationflags=c_flags)
            threading.Thread(target=self.doc_log_tu_bot, daemon=True).start()
        except Exception as e:
            self.after(0, lambda: self.log(f"❌ Lỗi chạy Bot: {e}", force=True))
            self.stop_bot()

    def stop_bot(self):
        if self.bot_process:
            self.log("🛑 Đang ra lệnh tắt bot...", force=True)
            try:
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(self.bot_process.pid)], capture_output=True, creationflags=0x08000000)
            except Exception:
                self.bot_process.kill()
            
            self.bot_process = None
            self.btn_start.configure(state="normal", text="▶ BẮT ĐẦU BOT DLS")
            self.btn_stop.configure(state="disabled")
            self.log("✅ Đã tiêu diệt hoàn toàn phiên Bot!", force=True)

    def doc_log_tu_tools(self):
        if self.tools_process and self.tools_process.stdout:
            for line in iter(self.tools_process.stdout.readline, ''):
                if line:
                    self.after(0, self.log, f"🛠️ {line.strip()}")
            if self.tools_process: self.tools_process.wait()
            self.tools_process = None
            self.after(0, lambda: self.btn_start_tools.configure(state="normal"))
            self.after(0, lambda: self.btn_stop_tools.configure(state="disabled"))

    def start_tools(self):
        if self.tools_process is not None: return
        self.btn_start_tools.configure(state="disabled")
        self.btn_stop_tools.configure(state="normal")
        my_env = os.environ.copy()
        my_env["PYTHONUNBUFFERED"] = "1"
        
        if getattr(sys, 'frozen', False):
            tools_cmd = ["tools.exe"]
        else:
            tools_cmd = ["python", "-X", "utf8", "tools.py"]

        try:
            self.tools_process = subprocess.Popen(tools_cmd, env=my_env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, creationflags=0x08000000 if getattr(sys, 'frozen', False) else 0)
            threading.Thread(target=self.doc_log_tu_tools, daemon=True).start()
        except: self.stop_tools()

    def stop_tools(self):
        if self.tools_process:
            try:
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(self.tools_process.pid)], capture_output=True, creationflags=0x08000000)
            except:
                self.tools_process.kill()
            self.tools_process = None
            self.btn_start_tools.configure(state="normal")
            self.btn_stop_tools.configure(state="disabled")

    def disconnect_adb(self):
        try:
            subprocess.run([self.adb_path, "disconnect"], capture_output=True, timeout=2.0, creationflags=0x08000000)
            self.log("✂ Đã ngắt kết nối ADB.", force=True)
        except:
            subprocess.run(["taskkill", "/F", "/IM", "adb.exe"], capture_output=True, creationflags=0x08000000)
        self.lbl_current_target.configure(text="🎯 IP: Đã ngắt | 🔌 ADB: Nội bộ", text_color="#ffc107")

    def xu_ly_tinh_port_thread(self):
        threading.Thread(target=self._logic_xu_ly_tinh_port, daemon=True).start()

    def _logic_xu_ly_tinh_port(self):
        if not os.path.exists(self.adb_path):
            self.after(0, lambda: self.log(f"❌ LỖI NGHIÊM TRỌNG: Không tìm thấy file {self.adb_path}", force=True))
            self.after(0, lambda: self.log("💡 HƯỚNG DẪN: Tạo thư mục 'adb' và đặt adb.exe vào đó!", force=True))
            return False

        try: idx = int(self.entry_instance_idx.get().strip())
        except: idx = 0
        clean_ip = f"127.0.0.1:{5555 + idx * 10}"
        
        self.after(0, lambda: self.log(f"🔄 Đang kết nối tới BlueStacks (Cổng: {clean_ip})...", force=True))
        try: subprocess.run([self.adb_path, "disconnect"], capture_output=True, timeout=2.0, creationflags=0x08000000)
        except: subprocess.run(["taskkill", "/F", "/IM", "adb.exe"], capture_output=True, creationflags=0x08000000)

        try: subprocess.run([self.adb_path, "connect", clean_ip], capture_output=True, timeout=3.0, creationflags=0x08000000)
        except: pass
        time.sleep(1) 
        
        try:
            test_alive = subprocess.run([self.adb_path, "-s", clean_ip, "shell", "echo", "ok"], capture_output=True, text=True, timeout=2.0, creationflags=0x08000000)
            if "ok" in test_alive.stdout:
                self.after(0, lambda: self.lbl_current_target.configure(text=f"🎯 IP: {clean_ip} | 🔌 ADB: Nội bộ", text_color="#28a745"))
                self.after(0, lambda: self.log(f"✅ Kết nối ADB Nội bộ thành công!", force=True))
                with open("config.py", "r", encoding="utf-8") as f: content = f.read()
                content = re.sub(r"^[ \t]*DEVICE_IP[ \t]*=.*$", f'DEVICE_IP = "{clean_ip}"', content, flags=re.MULTILINE)
                with open("config.py", "w", encoding="utf-8") as f: f.write(content)
                return True
            else:
                self.after(0, lambda: self.lbl_current_target.configure(text=f"❌ Thất bại: {clean_ip}", text_color="#dc3545"))
                return False
        except:
            self.after(0, lambda: self.lbl_current_target.configure(text="❌ Lỗi treo ADB", text_color="#dc3545"))
            return False

if __name__ == "__main__":
    app = MasterDashboard()
    app.mainloop()