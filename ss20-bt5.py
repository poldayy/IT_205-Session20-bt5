import logging
import sys
import unittest

# CẤU HÌNH BỘ GHI LOG (LOGGING STRATEGY)
logging.basicConfig(
    filename="fantasy_league.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8"
)

# DỮ LIỆU TUYỂN THỦ KHỞI TẠO
players = [
    {
        "player_id": "T101",
        "name": "Faker",
        "market_value": 5000,
        "fan_tokens": 1500,
        "match_points": 0,
        "form_multiplier": 1.0
    },
    {
        "player_id": "GEN01",
        "name": "Chovy",
        "market_value": 4800,
        "fan_tokens": 800,
        "match_points": 500,
        "form_multiplier": 1.2
    },
    {
        "player_id": "DRX01",
        "name": "Deft",
        "market_value": 3000,
        "fan_tokens": 0,
        "match_points": 0,
        "form_multiplier": 0.8
    }
]

# HÀM PHỤ TRỢ (HELPER FUNCTIONS)

def find_player_by_id(player_list: list, player_id: str):
    """
    Tìm kiếm tuyển thủ trong danh sách theo mã định danh ID.

    Args:
        player_list (list): Danh sách các dictionary tuyển thủ.
        player_id (str): Mã tuyển thủ cần tìm kiếm.

    Returns:
        dict: Dictionary của tuyển thủ nếu tìm thấy, ngược lại trả về None.
    """
    search_id = player_id.strip().upper()
    for player in player_list:
        if player.get("player_id", "").upper() == search_id:
            return player
    return None


def calc_actual_withdrawal(withdraw_amount: int) -> float:
    """
    Tính số token thực nhận sau khi khấu trừ 10% phí giao dịch hệ thống.

    Args:
        withdraw_amount (int): Số lượng token người dùng muốn rút.

    Returns:
        float: Số lượng token thực tế nhận về ví.
    """
    if withdraw_amount <= 0:
        raise ValueError("Số lượng token rút phải là số nguyên dương lớn hơn 0.")
    return withdraw_amount * 0.9


# CÁC HÀM NGHIỆP VỤ CHÍNH (BUSINESS LOGIC)

def display_market(player_list: list) -> None:
    """Hiển thị thông tin sàn giao dịch tuyển thủ dưới dạng bảng chuẩn hóa."""
    print("\n--- SÀN GIAO DỊCH TUYỂN THỦ ---")
    if not player_list:
        print("Sàn giao dịch hiện chưa có tuyển thủ nào.")
        logging.info("User viewed the player market (Empty).")
        return

    print(f"{'ID':<8} | {'Tên tuyển thủ':<13} | {'Giá trị thị trường':<18} | {'Fan Token':<9} | {'Điểm trận':<9} | {'Hệ số':<5} | Trạng thái đầu tư")
    print("-" * 95)
    
    for p in player_list:
        p_id = p.get("player_id", "Unknown")
        name = p.get("name", "Unknown")
        val = p.get("market_value", 0)
        tokens = p.get("fan_tokens", 0)
        pts = p.get("match_points", 0)
        mult = p.get("form_multiplier", 1.0)
        
        if tokens == 0:
            status = "Chưa có người đầu tư"
        elif tokens <= 1000:
            status = "Đang thu hút"
        else:
            status = "Tuyển thủ Hot"
            
        print(f"{p_id:<8} | {name:<13} | {val:<18,} | {tokens:<9,} | {pts:<9,} | {mult:<5.1f} | {status}")
    
    logging.info("User viewed the player market.")


def invest_tokens(player_list: list) -> None:
    """Xử lý nghiệp vụ đầu tư thêm Fan Token vào một tuyển thủ chuyên nghiệp."""
    print("\n--- ĐẦU TƯ FAN TOKEN ---")
    player_id = input("Nhập mã tuyển thủ: ")
    player = find_player_by_id(player_list, player_id)
    
    if not player:
        print("Không tìm thấy tuyển thủ!")
        logging.warning(f"Invest failed - Player {player_id.strip().upper()} not found")
        return

    while True:
        try:
            token_str = input("Nhập số token muốn đầu tư: ").strip()
            amount = int(token_str)
            if amount <= 0:
                print("Số token phải là số nguyên dương. Vui lòng nhập lại.")
                continue
            
            player["fan_tokens"] = player.get("fan_tokens", 0) + amount
            print(f"\nThành công: Đã đầu tư {amount} token vào tuyển thủ {player.get('name')}.")
            print(f"Số Fan Token hiện tại của {player.get('name')}: {player['fan_tokens']:,}")
            logging.info(f"Invested {amount} tokens into {player.get('player_id')}")
            break
        except ValueError:
            print("Số token phải là số nguyên dương. Vui lòng nhập lại.")
            logging.warning("Invalid token input while investing")


def withdraw_tokens(player_list: list) -> None:
    """Xử lý nghiệp vụ rút vốn hoàn trả Fan Token có khấu trừ phí giao dịch."""
    print("\n--- RÚT VỐN FAN TOKEN ---")
    player_id = input("Nhập mã tuyển thủ: ")
    player = find_player_by_id(player_list, player_id)
    
    if not player:
        print("Không tìm thấy tuyển thủ!")
        logging.warning(f"Withdraw failed - Player {player_id.strip().upper()} not found")
        return

    current_tokens = player.get("fan_tokens", 0)
    while True:
        try:
            withdraw_str = input("Nhập số token muốn rút: ").strip()
            amount = int(withdraw_str)
            if amount <= 0:
                print("Số token rút phải là số nguyên dương. Vui lòng nhập lại.")
                continue
                
            if amount > current_tokens:
                print(f"Không thể rút. Số token muốn rút vượt quá số Fan Token hiện có.")
                print(f"Fan Token hiện có của {player.get('name')}: {current_tokens:,}")
                logging.warning("Withdraw failed - Amount exceeds current fan tokens")
                return

            # Gọi hàm phụ trợ tính tiền thực nhận (Edge Case: Debug bảo vệ dòng tiền)
            actual_received = calc_actual_withdrawal(amount)
            fee = amount * 0.1
            
            player["fan_tokens"] = current_tokens - amount
            print(f"\nThành công: Đã rút {amount} token khỏi tuyển thủ {player.get('name')}.")
            print(f"Phí giao dịch 10%: {fee:.1f} token")
            print(f"Số token thực nhận về ví: {actual_received:.1f} token")
            print(f"Fan Token còn lại của {player.get('name')}: {player['fan_tokens']:,}")
            logging.info(f"Withdrawn {amount} tokens from {player.get('player_id')}. Actual received: {actual_received}")
            break
        except ValueError:
            print("Số token phải là số nguyên. Vui lòng nhập lại.")


def update_form(player_list: list) -> None:
    """Cập nhật hệ số phong độ thi đấu (Form Multiplier) của tuyển thủ."""
    print("\n--- CẬP NHẬT HỆ SỐ PHONG ĐỘ ---")
    player_id = input("Nhập mã tuyển thủ: ")
    player = find_player_by_id(player_list, player_id)
    
    if not player:
        print("Không tìm thấy tuyển thủ!")
        return

    while True:
        try:
            multiplier_str = input("Nhập hệ số phong độ mới (0.5 - 2.5): ").strip()
            multiplier = float(multiplier_str)
            
            if not (0.5 <= multiplier <= 2.5):
                print("Hệ số phong độ chỉ được nằm trong khoảng 0.5 đến 2.5.")
                continue
                
            player["form_multiplier"] = multiplier
            print(f"\nThành công: Đã cập nhật hệ số phong độ cho {player.get('name')}.")
            print(f"Hệ số mới: x{multiplier}")
            logging.info(f"Updated form multiplier for {player.get('player_id')} to {multiplier}")
            break
        except ValueError:
            print("Hệ số phong độ phải là số thực. Vui lòng nhập lại.")


def calculate_match_points(player_list: list) -> None:
    """Tính toán điểm tích lũy sau trận đấu dựa trên điểm gốc và hệ số phong độ."""
    print("\n--- CHẤM ĐIỂM SAU TRẬN ĐẤU ---")
    player_id = input("Nhập mã tuyển thủ: ")
    player = find_player_by_id(player_list, player_id)
    
    if not player:
        print("Không tìm thấy tuyển thủ!")
        return

    while True:
        try:
            base_points_str = input("Nhập điểm gốc của trận đấu: ").strip()
            base_points = int(base_points_str)
            if base_points < 0:
                print("Điểm trận đấu không được là số âm. Vui lòng nhập lại.")
                continue
                
            multiplier = player.get("form_multiplier", 1.0)
            earned_points = base_points * multiplier
            
            player["match_points"] = player.get("match_points", 0) + int(earned_points)
            print(f"\n>> Tuyển thủ {player.get('name')} nhận được {int(earned_points)} điểm (Hệ số x{multiplier}).")
            print(f"Tổng điểm: {player['match_points']:,}")
            logging.info(f"Added {earned_points} match points to {player.get('player_id')}")
            break
        except ValueError:
            print("Điểm số trận đấu phải là số nguyên hợp lệ.")


# VÒNG LẶP ĐIỀU KHIỂN TRUNG TÂM (MAIN LOOP)

def main_menu():
    while True:
        print("\n===== HỆ THỐNG RIKKEI ESPORTS FANTASY =====")
        print("1. Xem Sàn Giao Dịch Tuyển Thủ")
        print("2. Đầu tư Fan Token")
        print("3. Rút vốn (Hoàn trả Token)")
        print("4. Biến động phong độ (Cập nhật hệ số)")
        print("5. Chấm điểm sau trận đấu")
        print("6. Chạy chương trình kiểm thử (Unit Test)")
        print("7. Thoát hệ thống")
        print("==================================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()
        
        if choice == "1":
            display_market(players)
        elif choice == "2":
            invest_tokens(players)
        elif choice == "3":
            withdraw_tokens(players)
        elif choice == "4":
            update_form(players)
        elif choice == "5":
            calculate_match_points(players)
        elif choice == "6":
            print("\n--- KHỞI CHẠY KIỂM THỬ TỰ ĐỘNG (UNIT TEST SUITE) ---")
            suite = unittest.TestLoader().loadTestsFromTestCase(TestFantasyLogic)
            unittest.TextTestRunner(verbosity=2).run(suite)
        elif choice == "7":
            print("Đóng hệ thống Rikkei Esports Fantasy. Tạm biệt!")
            logging.info("System closed and exited by user.")
            sys.exit()
        else:
            print("Lựa chọn không hợp lệ! Vui lòng chọn lại từ 1 đến 7.")


# LỚP KIỂM THỬ TỰ ĐỘNG BẢO VỆ LOGIC (UNIT TEST SUITE)

class TestFantasyLogic(unittest.TestCase):
    """Lớp kiểm thử đơn vị tự động kiểm tra tính chính xác của dòng tiền và phí rút."""

    def test_valid_withdrawal_fee_calculation(self):
        """Kiểm thử rút 100 token: Trả về chính xác 90.0 token sau khi trừ 10% phí."""
        result = calc_actual_withdrawal(100)
        self.assertEqual(result, 90.0, "Thất bại: Thuật toán tính toán phí rút tiền bị sai lệch.")

    def test_negative_withdrawal_raises_value_error(self):
        """Kiểm thử nhập số âm hoặc số không: Phải ném ra ngoại lệ ValueError để bảo vệ hệ thống."""
        with self.assertRaises(ValueError):
            calc_actual_withdrawal(-50)
            
        with self.assertRaises(ValueError):
            calc_actual_withdrawal(0)


if __name__ == "__main__":
    main_menu()