# ========================================================================
# config.py (BẢN TỐI ƯU HÓA - ĐỘ PHÂN GIẢI CỐ ĐỊNH 960 x 540)
# ========================================================================

# 1. CẤU HÌNH KẾT NỐI ADB
ADB_PATH = r"D:/laptrinh/adb/adb.exe"
DEVICE_IP = "127.0.0.1:5555"

# 2. CÁC VÙNG QUÉT ẢNH (BBOX) - Tối ưu cho 960 x 540
VUNG_TOAN_MAN_HINH  = {'top': 0, 'left': 0, 'width': 960, 'height': 540}
VUNG_DONG_HO = {'top': 14, 'left': 372, 'width': 57, 'height': 27}
VUNG_CHE_DO_LIVE    = {'top': 220, 'left': 20, 'width': 420, 'height': 180}   # Khu vực nút LIVE ngoài sảnh chính
VUNG_TIM_TRAN_LIVE  = {'top': 380, 'left': 500, 'width': 400, 'height': 130}  # Khu vực nút Play màu xanh trong sảnh phụ
VUNG_CHECK_PRESSURE = {'top': 437, 'left': 746, 'width': 60, 'height': 23}    # Check phòng thủ
VUNG_TAP_TO_SKIP = {'top': 498, 'left': 390, 'width': 121, 'height': 17}
TOA_DO_TAM_ANALOG   = (134, 406)
TOA_DO_NUT_A        = (895, 476)
TOA_DO_NUT_B        = (777, 475)
TOA_DO_NUT_C        = (896, 358)
TOA_DO_TAP_TO_SKIP = (450, 506)
TOA_DO_CHE_DO_LIVE  = (245, 337)
TOA_DO_TIM_TRAN_LIVE= (241, 243)
TOA_DO_PRESSURE     = (776, 448)
# Menu tạm dừng & Xác nhận thoát (Đã rà soát chuẩn tỷ lệ 540p)
TOA_DO_PAUSE = (29, 25)
TOA_DO_CONCEDE_TRONG_PAUSE = (480, 360) 
TOA_DO_YES_XAC_NHAN        = (596, 329)
# 4. ĐƯỜNG DẪN ẢNH MẪU
ANH_LOGO_GAME = 'assets/logo_game.png'
ANH_X_ACCOUNT_GG     = 'assets/x_account_gg.png'
ANH_CHE_DO_LIVE      = 'assets/che_do_live.png'
ANH_CHON_TEAM        = 'assets/chon_team.png'
ANH_BEST_TEAM        = 'assets/best_team.png'
ANH_NUT_BACK         = 'assets/nut_back.png'
ANH_TIM_TRAN_LIVE    = 'assets/tim_tran_live.png'
ANH_NUT_CANCEL       = 'assets/wait_cancel.png'
ANH_X_CLOSE_OFFER    = 'assets/x_close_offer.png'
ANH_NUT_DISCARD      = 'assets/discard.png'
ANH_NUT_NO           = 'assets/no.png'
ANH_LOI_OK           = 'assets/ok.png'
ANH_LOI_RETRY = 'assets/loi_retry.png'
ANH_PAUSE = 'assets/pause.png'
ANH_MOC_45_PHUT      = 'assets/moc_45_phut.png'
ANH_CONTINUE         = 'assets/continue.png'
ANH_PRESSURE         = 'assets/pressure.png'
NGUONG_SANG_GRAY     = 225
NGUONG_PIXEL_CHU     = 40
BLUESTACKS_PATH = r"C:\Program Files\BlueStacks_nxt\HD-Player.exe"
ANH_TAP_TO_SKIP = 'assets/tap_to_skip.png'
ANH_CONCEDE = 'assets/concede.png'
VUNG_CONCEDE = {'top': 440, 'left': 275, 'width': 82, 'height': 23}
TOA_DO_CONCEDE = (316, 451)
ANH_YES = 'assets/yes.png'
VUNG_YES = {'top': 316, 'left': 558, 'width': 77, 'height': 27}
TOA_DO_YES = (596, 329)
ANH_BAN_TAY_DO = 'assets/ban_tay_do.png'
VUNG_BAN_TAY_DO = {'top': 231, 'left': 453, 'width': 51, 'height': 36}
TOA_DO_BAN_TAY_DO = (478, 249)
ANH_PAUSE_XAM = 'assets/pause_xam.png'
VUNG_PAUSE_XAM = {'top': 13, 'left': 19, 'width': 22, 'height': 22}
TOA_DO_PAUSE_XAM = (30, 24)
VUNG_PAUSE = {'top': 16, 'left': 20, 'width': 18, 'height': 18}
ANH_JOYSTICK_TAM = 'assets/joystick_tam.png'
VUNG_JOYSTICK_TAM = {'top': 372, 'left': 100, 'width': 69, 'height': 70}
TOA_DO_JOYSTICK_TAM = (134, 407)
ANH_MANUAL = 'assets/manual.png'
VUNG_MANUAL = {'top': 448, 'left': 831, 'width': 80, 'height': 19}
TOA_DO_MANUAL = (871, 457)
VUNG_LOI_RETRY = {'top': 336, 'left': 446, 'width': 66, 'height': 22}
TOA_DO_LOI_RETRY = (479, 347)
VUNG_LOGO_GAME = {'top': 111, 'left': 189, 'width': 52, 'height': 43}
TOA_DO_LOGO_GAME = (215, 132)
ANH_CLAIM_PRIZE = 'assets/claim_prize.png'
VUNG_CLAIM_PRIZE = {'top': 444, 'left': 507, 'width': 87, 'height': 19}
TOA_DO_CLAIM_PRIZE = (550, 453)
TOA_DO_NUT_Y = (780, 359)
ANH_CHANGE_PLAYER = 'assets/change_player.png'
VUNG_CHANGE_PLAYER = {'top': 68, 'left': 806, 'width': 22, 'height': 18}
TOA_DO_CHANGE_PLAYER = (817, 77)
ANH_RESUME = 'assets/resume.png'
VUNG_RESUME = {'top': 423, 'left': 491, 'width': 268, 'height': 55}
TOA_DO_RESUME = (625, 450)
TOA_DO_DONG_HO = (400, 27)
VUNG_TAKE_A_BREAK = {
    'left': 331,
    'top': 166,
    'width': 297,
    'height': 43
}

VUNG_CONTINUE_1 = {
    'left': 421,
    'top': 349,
    'width': 116,
    'height': 24
}
ANH_CONTINUE_1 = 'assets/continue_1.png'
