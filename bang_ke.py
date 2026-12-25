"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def _parse_office_index(offices, office_text):
    """Chuyển office_text (đếm từ 1) thành chỉ số 0-based; sai thì ValueError."""
    total = len(offices)
    raw = str(office_text).strip()
    try:
        idx_1_based = int(raw)
    except ValueError:
        raise ValueError(f"Bưu cục phải từ 1 đến {total}")
    if idx_1_based < 1 or idx_1_based > total:
        raise ValueError(f"Bưu cục phải từ 1 đến {total}")
    return idx_1_based - 1


def _normalize_code(code):
    """Kiểm tra và chuẩn hóa mã dạng VP + 4 chữ số; sai thì ValueError."""
    cleaned = str(code).strip().upper()
    if len(cleaned) != 6 or not cleaned.startswith("VP") or not cleaned[2:].isdigit():
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")
    return cleaned


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục thứ office_text (đếm từ 1); trả (mã, tên bưu cục).

    Kiểm tra theo thứ tự: số bưu cục, mã (VP và 4 chữ số, không trùng ở mọi bưu cục), giờ, giờ không sớm hơn bưu phẩm cuối.
    """
    # 1. Kiểm tra số bưu cục
    office_idx = _parse_office_index(offices, office_text)
    office_name, parcels = offices[office_idx]

    # 2. Kiểm tra định dạng mã
    normalized_code = _normalize_code(code)

    # 3. Kiểm tra trùng mã ở mọi bưu cục
    for _, existing_parcels in offices:
        for _, existing_code in existing_parcels:
            if existing_code.strip().upper() == normalized_code:
                raise ValueError(f"Mã bưu phẩm đã có: {normalized_code}")

    # 4. Kiểm tra giờ hợp lệ
    checked_time = check_time(time_text)

    # 5. Kiểm tra giờ không sớm hơn bưu phẩm cuối của bưu cục
    if parcels:
        last_time = parcels[-1][0]
        if checked_time < last_time:
            raise ValueError(f"Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục ({last_time})")

    parcels.append((checked_time, normalized_code))
    return (normalized_code, office_name)


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list MỚI; cùng giờ lấy left trước; trả (list, số phép so sánh)."""
    merged = []
    comparisons = 0
    i = 0
    j = 0
    left_len = len(left)
    right_len = len(right)

    while i < left_len and j < right_len:
        comparisons += 1
        # Dùng <= để bảo đảm cùng giờ thì ưu tiên phần tử từ left (bưu cục đứng trước)
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    if i < left_len:
        merged.extend(left[i:])
    if j < right_len:
        merged.extend(right[j:])

    return (merged, comparisons)


def merge_all(offices):
    """Bảng kê chung: trộn lần lượt từng bưu cục vào kết quả (bắt đầu từ list rỗng); trả (list MỚI, tổng số phép so sánh).

    Cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Không sửa dữ liệu bưu cục.
    """
    if not offices:
        return ([], 0)

    # Trường hợp chỉ có 1 bưu cục: trả về bản sao mới, không tham chiếu chung list gốc
    if len(offices) == 1:
        return (list(offices[0][1]), 0)

    result = []
    total_comparisons = 0

    for _, parcels in offices:
        result, comps = merge_two(result, parcels)
        total_comparisons += comps

    return (result, total_comparisons)


def in_window(offices, start_text, end_text):
    """Các bưu phẩm của bảng kê chung có giờ nhận từ start đến end (tính cả hai đầu)."""
    start_time = check_time(start_text)
    end_time = check_time(end_text)
    if start_time > end_time:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")

    merged_rows, _ = merge_all(offices)
    return [row for row in merged_rows if start_time <= row[0] <= end_time]