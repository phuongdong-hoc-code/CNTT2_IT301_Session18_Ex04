# Phân tích và thiết kế: Bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các bưu cục | Chọn `1` (`str`) | `1. Cầu Giấy: 3 bưu phẩm` ... | Bưu cục rỗng: `0 bưu phẩm`; không sửa dữ liệu. |
| 2. Nhận bưu phẩm | Bưu cục (`str`), Mã (`str`), Giờ (`str`) | `Đã nhận <mã> tại bưu cục <tên>` | Thứ tự lỗi: `Bưu cục phải từ 1 đến <k>`, `Mã bưu phẩm phải có dạng VP và 4 chữ số`, `Mã bưu phẩm đã có: <mã>`, `Giờ phải có dạng HH:MM từ 06:00 đến 21:00`, `Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)`. |
| 3. Xem bảng kê chung | Chọn `3` (`str`) | Các dòng `1. 06:55 | VP1003` và `Tổng <n> bưu phẩm, <c> phép so sánh` | Không có / mọi bưu cục rỗng: rỗng, `0 phép so sánh`. 1 bưu cục: trả list mới. |
| 4. Xem bưu phẩm trong khung giờ | Giờ đầu (`str`), Giờ cuối (`str`) | Các dòng bưu phẩm trong `[start, end]` | Không có: `Không có bưu phẩm trong khung giờ này`. Ngược giờ: `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`. |
| 5. Thoát | Chọn `5` (`str`) | `Tạm biệt!` | Lựa chọn sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `offices = make_offices()`.
2. Vòng lặp `while True`: in menu (`show_menu()`), đọc `choice`.
3. Xử lý nhánh `1`–`5` (bắt `ValueError` ở nhánh `2`, `4` và in `Lỗi: <thông báo>`, không dừng chương trình).

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_all`
- Nếu `offices` rỗng -> trả `([], 0)`.
- Nếu `len(offices) == 1` -> trả `(list(offices[0][1]), 0)`.
- Khởi tạo `result = []`, `total_comparisons = 0`.
- Duyệt từng `(_, parcels)` trong `offices`:
  - `result, comps = merge_two(result, parcels)`
  - `total_comparisons += comps`
- Trả `(result, total_comparisons)`.

### Lưu đồ
```text
[Bắt đầu merge_all(offices)]
             |
   offices rỗng? --(Đúng)--> [([], 0)]
             |
    len == 1? -----(Đúng)--> [(list(offices[0][1]), 0)]
             |
  result=[], total=0
             v
  For (_, parcels) in offices:
     result, c = merge_two(result, parcels)
     total += c
             |
      [Trả (result, total)]
```

### Chạy tay trên dữ liệu mẫu (`make_offices()`)
- Sau bưu cục 1 (Cầu Giấy - 3): `[07:10:VP1001, 08:40:VP1004, 10:05:VP1007]`, số so sánh: **0**.
- Sau bưu cục 2 (Hà Đông - 2): trộn với `[07:10:VP1002, 09:00:VP1005]` -> **4** phép so sánh (tích lũy: **4**).
- Sau bưu cục 3 (Long Biên - 3): trộn với `[06:55:VP1003, 08:40:VP1006, 11:30:VP1008]` -> **7** phép so sánh (tích lũy: **11**).

## 4. Quy định cùng giờ

Trong `merge_two(left, right)`, điều kiện so sánh là `left[i][0] <= right[j][0]`:
- Khi hai bưu phẩm có **cùng giờ nhận**, điều kiện `<=` chọn phần tử ở `left` trước và tăng con trỏ `i`.
- `merge_all` trộn lần lượt từng bưu cục từ đầu danh sách `offices` vào `result`, trong đó `result` luôn được truyền làm tham số `left` của `merge_two(result, parcels)`.
- Nhờ vậy, bưu phẩm của bưu cục đứng trước luôn giữ được thứ tự đứng trước bưu phẩm cùng giờ của bưu cục đứng sau (tính ổn định — stability). Ví dụ: `VP1001` (Cầu Giấy, `07:10`) luôn đứng trước `VP1002` (Hà Đông, `07:10`).
- Ngoài ra, `merge_two` và `merge_all` tạo list mới và không sửa đổi danh sách gốc của từng bưu cục.

## 5. Chi phí khi có k bưu cục

Giả sử có $k$ bưu cục, mỗi bưu cục có $m$ bưu phẩm (tổng cộng $N = k \cdot m$ bưu phẩm):
- **Số phần tử được chép qua các lần trộn lần lượt:**
  - Lần 1: trộn `[]` với bưu cục 1 ($m$) -> chép $m$ phần tử.
  - Lần 2: trộn $m$ với bưu cục 2 ($m$) -> chép $2m$ phần tử.
  - ...
  - Lần $k$: trộn $(k-1)m$ với bưu cục $k$ ($m$) -> chép $km$ phần tử.
  - Tổng số phần tử được chép:
    $$m + 2m + 3m + \dots + km = rac{k(k+1)}{2} m pprox rac{k^2 m}{2}$$
  - Độ phức tạp thời gian của trộn lần lượt: $O(k^2 m)$.
- **Gợi ý cách trộn khác tốn ít hơn (chỉ mô tả):**
  - **Trộn theo cặp / chia để trị (Pairwise / Tournament merge):** Gộp từng cặp bưu cục (0 với 1, 2 với 3, ...), sau đó tiếp tục gộp các kết quả trung gian theo từng vòng cho đến khi còn 1 bảng kê. Giảm chi phí xuống $O(km \log k)$.
  - **Min-heap (hàng đợi ưu tiên kích thước $k$):** Đưa phần tử đầu tiên của mỗi bưu cục (kèm chỉ số bưu cục và chỉ số phần tử) vào heap; mỗi bước lấy phần tử nhỏ nhất (phá hòa theo chỉ số bưu cục) và đẩy phần tử kế tiếp của bưu cục đó vào. Chi phí $O(km \log k)$, rất phù hợp với bài toán 20 bưu cục, 40.000 bưu phẩm.
