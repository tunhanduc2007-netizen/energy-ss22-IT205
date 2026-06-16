import logging


def show_menu():
    width = 65
    print("=" * width)
    print("SMART ENERGY MONITOR - PHÒNG CƠ ĐIỆN".center(width))
    print("=" * width)
    print("1. Xem danh sách thiết bị giám sát")
    print("2. Cập nhật chỉ số điện tiêu thụ (Check-in)")
    print("3. Kích hoạt trạng thái cảnh báo quá tải")
    print("4. Tính tổng lượng điện & Chi phí năng lượng")
    print("5. Thoát chương trình")
    print("=" * width)


def show_devices(devices):
    if len(devices) == 0:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return

    print(f"{'Mã':<10}{'Vị trí':<25}{'Chỉ số cũ':>12}"
          f"{'Chỉ số mới':>15}{'Trạng thái':>15}")
    print("-" * 80)

    for device in devices:
        print(f"{device['id']:<10}{device['location']:<25}"
              f"{device['old_index']:>12}"
              f"{device['new_index']:>15}"
              f"{device['status']:>15}")


def find_device(devices, device_id):
    for device in devices:
        if device["id"] == device_id:
            return device
    return None


def input_index(message):
    while True:
        try:
            value = float(input(message))

            if value < 0:
                print("[Lỗi] (ERR-E03): Chỉ số điện phải >= 0!")
            else:
                return value

        except ValueError:
            print("[Lỗi] (ERR-E03): Định dạng không hợp lệ!")
            logging.error("Người dùng nhập sai định dạng số.")


def update_indices(devices):
    device_id = input("Nhập mã thiết bị cần cập nhật: ").strip()
    device = find_device(devices, device_id)

    if device is None:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại!")
        return

    old_index = input_index("Nhập chỉ số cũ: ")

    while True:
        new_index = input_index("Nhập chỉ số mới: ")

        if new_index < old_index:
            print("[Lỗi] (ERR-E02): Chỉ số mới không được nhỏ hơn chỉ số cũ!")
        else:
            break

    device["old_index"] = old_index
    device["new_index"] = new_index

    print("[Thành công]: Đã cập nhật chỉ số cho thiết bị", device_id)
    logging.info("Đã check-in số liệu cho thiết bị " + device_id)


def trigger_overload_alert(devices):
    device_id = input("Nhập mã thiết bị cần kiểm tra: ").strip()
    device = find_device(devices, device_id)

    if device is None:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại!")
        return

    if device["status"] == "Overload":
        print("[Lỗi] (ERR-E04): Thiết bị đã OVERLOAD từ trước!")
        return

    used = device["new_index"] - device["old_index"]

    if used > 5000:
        device["status"] = "Overload"
        print("[Thành công]: Thiết bị", device_id,
              "đã được chuyển sang OVERLOAD")

        logging.warning("Thiết bị " + device_id + " đã vượt ngưỡng an toàn!")
    else:
        print("Thiết bị chưa vượt ngưỡng quá tải.")


def calculate_energy_financials(devices):
    total_kwh = 0

    for device in devices:
        used = device["new_index"] - device["old_index"]
        total_kwh = total_kwh + used

    total_money = total_kwh * 3000

    if total_kwh >= 50000:
        discount = 3
    else:
        discount = 0

    final_money = total_money - total_money * discount / 100

    return total_kwh, discount, final_money


def main():
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    devices = [
        {
            "id": "M01",
            "location": "Mechanical Shop A",
            "old_index": 1200,
            "new_index": 4500,
            "status": "Normal"
        },
        {
            "id": "M02",
            "location": "Assembly Line B",
            "old_index": 2300,
            "new_index": 8500,
            "status": "Overload"
        }
    ]

    while True:
        show_menu()

        try:
            choice = int(input("Mời chọn chức năng (1-5): "))
        except ValueError:
            print("[Lỗi] (ERR-E05): Vui lòng nhập số từ 1 đến 5!")
            continue

        if choice == 1:
            show_devices(devices)

        elif choice == 2:
            update_indices(devices)

        elif choice == 3:
            trigger_overload_alert(devices)

        elif choice == 4:
            total_kwh, discount, final_money = calculate_energy_financials(
                devices
            )

            print("Tổng lượng điện tiêu thụ:", total_kwh, "kWh")
            print("Chiết khấu:", discount, "%")
            print("Tổng tiền sau chiết khấu:",
                  f"{final_money:,.0f}", "VND")

        elif choice == 5:
            print("Tạm biệt! Chương trình kết thúc.")
            break

        else:
            print("[Lỗi] (ERR-E05): Vui lòng nhập đúng số từ 1 đến 5!")


main()