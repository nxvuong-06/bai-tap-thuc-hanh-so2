
import sys
import threading
import queue
import random
import time
import logging
from datetime import datetime

# ==================================================
# 1. CẤU HÌNH UTF-8 - KHẮC PHỤC LỖI TIẾNG VIỆT
# ==================================================

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


# ==================================================
# 2. CẤU HÌNH GHI NHẬT KÝ
# ==================================================

logging.basicConfig(
    filename="restaurant_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(message)s",
    encoding="utf-8"
)


# ==================================================
# 3. KHỞI TẠO DANH SÁCH MÓN ĂN
# ==================================================

danh_sach_mon = [
    "Phở bò",
    "Bún chả",
    "Nem rán",
    "Chả cá Lã Vọng",
    "Bánh cuốn",
    "Gỏi cuốn",
    "Cơm rang",
    "Mì xào",
    "Lẩu hải sản",
    "Gà nướng",
    "Bò lúc lắc",
    "Canh chua",
    "Cá kho tộ",
    "Bún riêu",
    "Tôm hấp",
    "Súp cua",
    "Bánh xèo",
    "Chè sen",
    "Cá chiên",
    "Thịt nướng"
]


def tao_mon_an(so_mon):
    ds_mon = []

    for i in range(1, so_mon + 1):
        mon = {
            "ma": f"MA{i:03d}",
            "ten": danh_sach_mon[i - 1],
            "thoi_gian": random.randint(1, 5)
        }

        ds_mon.append(mon)

    return ds_mon


# ==================================================
# 4. KHỞI TẠO HÀNG ĐỢI VÀ KHÓA ĐỒNG BỘ
# ==================================================

hang_doi = queue.Queue()

lock = threading.Lock()

thong_ke = {}


# ==================================================
# 5. HÀM XỬ LÝ CỦA ĐẦU BẾP
# ==================================================

def dau_bep(ten_dau_bep):

    while True:

        # Lấy món ăn từ hàng đợi FIFO
        try:
            mon = hang_doi.get_nowait()

        except queue.Empty:
            break

        try:
            # Ghi nhận thời điểm bắt đầu
            bat_dau = datetime.now()
            timestamp_start = time.perf_counter()

            print(
                f"{ten_dau_bep} đang nấu món "
                f"{mon['ten']} trong "
                f"{mon['thoi_gian']} giây..."
            )

            # Mô phỏng chế biến món ăn
            # Không giữ Lock trong lúc sleep
            time.sleep(mon["thoi_gian"])

            # Ghi nhận thời điểm kết thúc
            ket_thuc = datetime.now()
            timestamp_end = time.perf_counter()

            thoi_gian_thuc_te = (
                timestamp_end - timestamp_start
            )

            print(
                f"{ten_dau_bep} đã hoàn thành món "
                f"{mon['ten']}!"
            )

            # Cập nhật thống kê an toàn bằng Lock
            with lock:

                thong_ke[ten_dau_bep]["so_mon"] += 1

                thong_ke[ten_dau_bep]["tong_thoi_gian"] += (
                    thoi_gian_thuc_te
                )

                thong_ke[ten_dau_bep]["danh_sach"].append(
                    mon["ten"]
                )

                # Ghi thông tin vào file log
                logging.info(
                    f"Mã món: {mon['ma']} | "
                    f"Tên món: {mon['ten']} | "
                    f"Đầu bếp: {ten_dau_bep} | "
                    f"Bắt đầu: {bat_dau} | "
                    f"Kết thúc: {ket_thuc} | "
                    f"Thời gian thực tế: "
                    f"{thoi_gian_thuc_te:.2f} giây"
                )

        finally:
            # Thông báo món ăn đã được xử lý xong
            hang_doi.task_done()


# ==================================================
# 6. HÀM NHẬP VÀ KIỂM TRA DỮ LIỆU
# ==================================================

def nhap_so_luong(thong_bao, min_value, max_value):

    while True:

        try:
            n = int(input(thong_bao))

            if min_value <= n <= max_value:
                return n

            print(
                f"Vui lòng nhập số từ "
                f"{min_value} đến {max_value}!"
            )

        except ValueError:
            print("Lỗi: Vui lòng nhập một số nguyên hợp lệ!")


# ==================================================
# 7. HÀM HIỂN THỊ THỐNG KÊ
# ==================================================

def hien_thi_thong_ke():

    print("\n")
    print("=" * 70)
    print("             BẢNG THỐNG KÊ KẾT QUẢ")
    print("=" * 70)

    for ten, data in thong_ke.items():

        print(f"\nTên đầu bếp: {ten}")

        print(
            f"Số lượng món đã chế biến: "
            f"{data['so_mon']}"
        )

        print(
            f"Tổng thời gian chế biến: "
            f"{data['tong_thoi_gian']:.2f} giây"
        )

        print("Danh sách món ăn đã hoàn thành:")

        if data["danh_sach"]:

            for mon in data["danh_sach"]:
                print(f"   - {mon}")

        else:
            print("   - Chưa chế biến món nào")

        print("-" * 70)


# ==================================================
# 8. CHƯƠNG TRÌNH CHÍNH
# ==================================================

def main():

    print("=" * 70)
    print("          NHÀ HÀNG THỦY TẠ - MÔ PHỎNG ĐA LUỒNG")
    print("=" * 70)

    # Nhập số lượng đầu bếp
    so_dau_bep = nhap_so_luong(
        "Nhập số lượng đầu bếp (1-100): ",
        1,
        100
    )

    # Nhập số lượng món ăn
    so_mon = nhap_so_luong(
        "Nhập số lượng món ăn (10-20): ",
        10,
        20
    )

    # Tạo danh sách món ăn
    ds_mon = tao_mon_an(so_mon)

    # Hiển thị danh sách món ăn
    print("\n")
    print("=" * 70)
    print("                  DANH SÁCH MÓN ĂN")
    print("=" * 70)

    print(
        f"{'Mã món':<12}"
        f"{'Tên món ăn':<30}"
        f"{'Thời gian nấu':<15}"
    )

    print("-" * 70)

    for mon in ds_mon:

        print(
            f"{mon['ma']:<12}"
            f"{mon['ten']:<30}"
            f"{mon['thoi_gian']} giây"
        )

        # Đưa món ăn vào hàng đợi
        hang_doi.put(mon)

    print("-" * 70)

    # Khởi tạo thống kê cho từng đầu bếp
    threads = []

    for i in range(1, so_dau_bep + 1):

        ten = f"Đầu bếp {i}"

        thong_ke[ten] = {
            "so_mon": 0,
            "tong_thoi_gian": 0.0,
            "danh_sach": []
        }

        # Tạo luồng đầu bếp
        t = threading.Thread(
            target=dau_bep,
            args=(ten,),
            name=ten
        )

        threads.append(t)

    # Bắt đầu chế biến
    print("\n")
    print("=" * 70)
    print("                 BẮT ĐẦU CHẾ BIẾN")
    print("=" * 70)

    start = time.perf_counter()

    # Khởi động tất cả đầu bếp
    for t in threads:
        t.start()

    # Chờ tất cả đầu bếp hoàn thành
    for t in threads:
        t.join()

    # Đảm bảo hàng đợi đã được xử lý hết
    hang_doi.join()

    end = time.perf_counter()

    # Hiển thị thống kê
    hien_thi_thong_ke()

    # Hiển thị tổng thời gian
    print("\n")
    print("=" * 70)

    print(
        f"Tổng thời gian hoạt động: "
        f"{end - start:.2f} giây"
    )

    print(
        f"Tổng số món ăn đã chế biến: "
        f"{sum(data['so_mon'] for data in thong_ke.values())}"
    )

    print(
        "\nTất cả các món ăn đã được chế biến xong!"
    )

    print("=" * 70)

    print("\nNhật ký hoạt động đã được lưu vào restaurant_log.txt")


# ==================================================
# 9. KHỞI CHẠY CHƯƠNG TRÌNH
# ==================================================

if __name__ == "__main__":
    main()
