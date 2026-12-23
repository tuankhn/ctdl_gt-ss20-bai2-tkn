"""Bảng thi đua tài xế FUTA: xếp nhiều tiêu chí bằng sorted, key và tính ổn định."""

RULES = ("thi đua", "danh bạ")


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def _sort_drivers(drivers, rule_norm):
    """Sắp xếp list tài xế theo quy tắc đã chuẩn hóa (không sửa list gốc)."""
    if rule_norm == "thi đua":
        # Một lượt: điểm giảm dần (-d[3]), cùng điểm thì số chuyến giảm dần (-d[2]),
        # cùng nữa thì mã tăng dần (d[0]).
        return sorted(drivers, key=lambda d: (-d[3], -d[2], d[0]))

    # Danh bạ (hai lượt dựa trên tính ổn định của sorted / Timsort):
    # Lượt 1: xếp theo mã tăng dần (d[0]).
    by_code = sorted(drivers, key=lambda d: d[0])
    # Lượt 2: xếp theo tên giảm dần (d[1], reverse=True); cùng tên giữ nguyên mã tăng dần.
    return sorted(by_code, key=lambda d: d[1], reverse=True)


def valid_drivers(drivers):
    """Trả (list tài xế hợp lệ, list thông báo bỏ qua); điểm phải từ 0 đến 5, số chuyến không âm."""
    good = []
    skipped = []
    for driver in drivers:
        code, _name, trips, score = driver
        if not (0 <= score <= 5):
            skipped.append(f"Bỏ qua {code}: điểm {score}")
        elif trips < 0:
            skipped.append(f"Bỏ qua {code}: số chuyến {trips}")
        else:
            good.append(driver)
    return good, skipped


def rank_drivers(drivers, rule):
    """List mã tài xế theo quy tắc; quy tắc sai trả thông báo "Quy tắc không hợp lệ: ..."."""
    rule_norm = normalize(rule)
    if rule_norm not in RULES:
        return f"Quy tắc không hợp lệ: {rule}"
    ordered = _sort_drivers(drivers, rule_norm)
    return [driver[0] for driver in ordered]


def board(drivers, rule, k):
    """Bảng k dòng "1. TX098 Hưng 4.9 điểm, 61 chuyến" sau khi bỏ bản ghi lỗi, rồi các dòng "Bỏ qua ..."."""
    rule_norm = normalize(rule)
    if rule_norm not in RULES:
        return [f"Quy tắc không hợp lệ: {rule}"]
    good, skipped = valid_drivers(drivers)
    top = [] if k <= 0 else _sort_drivers(good, rule_norm)[:k]
    lines = [
        f"{index}. {code} {name} {score} điểm, {trips} chuyến"
        for index, (code, name, trips, score) in enumerate(top, start=1)
    ]
    return lines + skipped


if __name__ == "__main__":
    drivers = [("TX204", "Minh", 52, 4.8), ("TX117", "Khang", 61, 4.9), ("TX309", "Long", 48, 4.8),
               ("TX150", "Minh", 52, 4.8), ("TX221", "Tâm", 40, 4.6), ("TX098", "Hưng", 61, 4.9),
               ("TX999", "Phúc", 30, 5.5)]
    print("\n".join(board(drivers, "Thi đua", 4)))
    print("Danh bạ:", rank_drivers(valid_drivers(drivers)[0], " danh bạ "))
    print(board(drivers, "doanh thu", 3))
    print(len(board(drivers, "thi đua", 0)), len(board(drivers, "thi đua", 99)))
