"""Chạy dữ liệu phân tích và đo kịch bản 100.000 tài xế: python kiem_chung.py."""
import platform
from time import perf_counter

from so_tai_xe import DriverRegistry, HashTable, is_valid_code


def check_cases():
    registry = DriverRegistry()
    result = registry.register(" tx1002 ", "Bình")
    assert result == "Đã đăng ký TX1002: Bình"
    result = [registry.lookup(code) for code in (" tx1002 ", "Tx1002", "TX1002")]
    assert result == ["TX1002 | Bình | Nghỉ"] * 3
    print("1. Ba kiểu mã:", result)

    result = registry.register("Tx1002", "Tên mới")
    assert result == "Mã đã tồn tại: TX1002"
    assert registry.lookup("TX1002") == "TX1002 | Bình | Nghỉ"
    assert registry._table.size() == 1
    print("2. Trùng mã:", result, ";", registry.lookup("TX1002"))

    bad_codes = ("", "TX", "TX123", "TX123456", "TX12a4", "AB1234")
    result = [registry.register(code, "X") for code in bad_codes]
    assert result == ["Mã không hợp lệ: " + code.strip().upper() for code in bad_codes]
    assert registry._table.size() == 1 and registry.count_available() == 0
    print("3. Mã sai:", result)

    counts = []
    for status in ("Sẵn sàng", "Sẵn sàng", "Nghỉ", "Sẵn sàng", "Đang chở khách"):
        registry.set_status(" tx1002 ", status)
        counts.append(registry.count_available())
    assert counts == [1, 1, 0, 1, 0]
    print("4. Bộ đếm qua các lần đổi:", counts)

    result = [registry.set_status("TX9999", "Bay"), registry.set_status("TX9999", "Nghỉ")]
    assert result == ["Trạng thái không hợp lệ: Bay", "Không có tài xế TX9999"]
    assert registry.count_available() == 0
    assert registry.lookup("TX1002") == "TX1002 | Bình | Đang chở khách"
    print("5. Lệnh từ chối:", result, "; bộ đếm:", registry.count_available())

    valid_codes = ("TX0000", "TX9999", "TX00000", "TX99999")
    result = [is_valid_code(code) for code in valid_codes]
    assert result == [True, True, True, True]
    print("6. Biên 4/5 chữ số:", result)

    result = registry.lookup(" tx7777 ")
    assert result == "Không có tài xế TX7777"
    print("7. Tra cứu mã chưa đăng ký:", result)


def large_scenario():
    """Đúng workload của test gốc; thời gian gồm tạo mã và định dạng thông báo."""
    registry = DriverRegistry()
    for i in range(100000):
        registry.register("TX%05d" % i, "Tài xế")
        if i % 2:
            registry.set_status("TX%05d" % i, "Sẵn sàng")
    total = 0
    for _ in range(100000):
        total += registry.count_available()
    return registry, total


def main():
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}")
    check_cases()
    started = perf_counter()
    registry, total = large_scenario()
    elapsed = perf_counter() - started
    assert type(registry._table) is HashTable
    assert registry._table.size() == 100000
    assert registry.count_available() == 50000 and total == 5000000000
    assert registry.lookup("TX54321") == "TX54321 | Tài xế | Sẵn sàng"
    print(f"8. 100.000 tài xế: {elapsed:.6f} giây; số sẵn sàng: {registry.count_available()}; tổng: {total}")
    print("TX54321:", registry.lookup("TX54321"))
    assert elapsed < 3, "Kịch bản phải hoàn thành trong 3 giây trên máy chạy"


if __name__ == "__main__":
    main()
