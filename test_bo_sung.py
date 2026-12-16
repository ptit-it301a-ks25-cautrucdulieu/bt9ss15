"""Kiểm tra thêm hợp đồng mã, chuyển trạng thái và dữ liệu sau mở rộng."""
from so_tai_xe import DriverRegistry, is_valid_code


def test_code_boundaries_and_ascii_digits():
    for code in ("TX0000", "TX9999", "TX00000", "TX99999"):
        assert is_valid_code(code) is True
    for code in ("TX123", "TX123456", "TX12A4", "TX１２３４", "TX12²4"):
        assert is_valid_code(code) is False


def test_duplicate_keeps_original_name_status_and_count():
    registry = DriverRegistry()
    registry.register("TX1001", "An")
    registry.set_status("TX1001", "Sẵn sàng")
    assert registry.register(" tx1001 ", "Tên mới") == "Mã đã tồn tại: TX1001"
    assert registry.lookup("Tx1001") == "TX1001 | An | Sẵn sàng"
    assert registry._table.size() == 1
    assert registry.count_available() == 1


def test_all_status_transitions_update_counter_once():
    registry = DriverRegistry()
    registry.register("TX1001", "An")
    assert registry.count_available() == 0
    for status, expected in (
        ("Sẵn sàng", 1), ("Sẵn sàng", 1), ("Nghỉ", 0),
        ("Nghỉ", 0), ("Đang chở khách", 0), ("Sẵn sàng", 1),
        ("Đang chở khách", 0),
    ):
        assert registry.set_status(" tx1001 ", status) == f"TX1001: {status}"
        assert registry.count_available() == expected


def test_rejected_calls_leave_registry_unchanged():
    registry = DriverRegistry()
    registry.register("TX1001", "An")
    registry.set_status("TX1001", "Sẵn sàng")
    assert registry.register(" tx12a4 ", "X") == "Mã không hợp lệ: TX12A4"
    assert registry.set_status(" tx9999 ", "Bay") == "Trạng thái không hợp lệ: Bay"
    assert registry.set_status(" tx9999 ", "Nghỉ") == "Không có tài xế TX9999"
    assert registry.lookup(" tx9999 ") == "Không có tài xế TX9999"
    assert registry.lookup("TX1001") == "TX1001 | An | Sẵn sàng"
    assert registry._table.size() == 1
    assert registry.count_available() == 1


def test_status_updates_existing_mutable_record_without_put():
    registry = DriverRegistry()
    registry.register("TX1001", "An")
    driver = registry._table.get("TX1001")

    def forbid_put(*args):
        raise AssertionError("Đổi trạng thái không cần put lại")

    registry._table.put = forbid_put
    assert registry.set_status("TX1001", "Sẵn sàng") == "TX1001: Sẵn sàng"
    assert registry._table.get("TX1001") is driver
    assert driver == ["An", "Sẵn sàng"]


def test_resize_preserves_records_and_available_count():
    registry = DriverRegistry()
    for i in range(200):
        registry.register(f"TX{i:04d}", f"Tài xế {i}")
        if i % 2:
            registry.set_status(f"TX{i:04d}", "Sẵn sàng")
    assert registry._table.size() == 200
    assert registry._table.load_factor() <= 0.75
    assert registry.count_available() == 100
    for i in range(200):
        expected_status = "Sẵn sàng" if i % 2 else "Nghỉ"
        assert registry.lookup(f"TX{i:04d}") == f"TX{i:04d} | Tài xế {i} | {expected_status}"
