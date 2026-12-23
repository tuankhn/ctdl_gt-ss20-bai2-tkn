# Phân tích và thiết kế: bảng thi đua tài xế

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `valid_drivers(drivers)` | `list[tuple[str, str, int, float]]` — mỗi phần tử là `(mã, tên, số_chuyến, điểm)` | `tuple[list[tuple], list[str]]` gồm `(good, skipped)`: danh sách tài xế hợp lệ và danh sách thông báo lỗi (rỗng nếu không có lỗi), giữ nguyên thứ tự ban đầu | **Bẫy 3**: điểm ngoài `[0, 5]` → `"Bỏ qua <mã>: điểm <điểm>"`; số chuyến âm → `"Bỏ qua <mã>: số chuyến <số_chuyến>"`. Kiểm tra điểm trước, số chuyến sau. **Bẫy 5**: không sửa list gốc |
| `rank_drivers(drivers, rule)` | `drivers: list[tuple[str, str, int, float]]`, `rule: str` | `list[str]` — danh sách mã tài xế đã xếp theo quy tắc `"thi đua"` hoặc `"danh bạ"` | **Bẫy 1**: ba tầng bằng nhau trong thi đua → mã tăng dần. **Bẫy 2**: danh bạ tên giảm dần nhưng cùng tên mã tăng dần. **Bẫy 4**: `rule` viết hoa/thừa khoảng trắng vẫn nhận nhờ `normalize`; quy tắc sai → chuỗi `"Quy tắc không hợp lệ: <rule>"`. **Bẫy 5**: không sửa `drivers`, 5.000 phần tử chạy `< 1s` |
| `board(drivers, rule, k)` | `drivers: list[tuple[str, str, int, float]]`, `rule: str`, `k: int` | `list[str]` — `k` dòng xếp hạng dạng `"1. TX098 Hưng 4.9 điểm, 61 chuyến"`, nối thêm các dòng `"Bỏ qua ..."` ở cuối | **Bẫy 3**: bản ghi lỗi không vào xếp hạng, chỉ xuất hiện ở cuối theo thứ tự ban đầu. **Bẫy 4**: `rule` viết hoa/thừa khoảng trắng vẫn nhận; `rule` sai → `["Quy tắc không hợp lệ: <rule>"]`; `k <= 0` → không có dòng xếp hạng (chỉ còn các dòng `Bỏ qua ...`); `k > len(good)` → lấy hết `good`. **Bẫy 5**: không sửa `drivers` |

## 2. Khóa cho quy tắc thi đua

Quy tắc **thi đua** yêu cầu:
1. Điểm hài lòng **giảm dần**
2. Cùng điểm → số chuyến **giảm dần**
3. Cùng điểm và cùng số chuyến → mã **tăng dần**

Vì `sorted()` của Python mặc định sắp xếp **tăng dần**, ta dùng một lượt duy nhất với khóa tuple:

```python
key=lambda d: (-d[3], -d[2], d[0])
```

- `-d[3]`: đổi dấu điểm hài lòng (`float`/`int`). Điểm càng lớn thì `-d[3]` càng nhỏ → đứng trước.
- `-d[2]`: đổi dấu số chuyến (`int`). Số chuyến càng lớn thì `-d[2]` càng nhỏ → đứng trước.
- `d[0]`: giữ nguyên mã (`str`) → xếp tăng dần từ nhỏ đến lớn.

**Vì sao đổi dấu được ở đây?**
Vì cả hai tiêu chí giảm dần (`điểm` và `số chuyến`) đều là **kiểu số** (hỗ trợ toán tử một ngôi `-` bảo toàn nghịch đảo thứ tự: $a > b \iff -a < -b$). Do đó, không cần dùng `reverse=True` cho toàn bộ tuple — tránh làm đảo ngược luôn chiều của mã tài xế `d[0]`.

## 3. Danh bạ bằng hai lượt

Trong quy tắc **danh bạ**, tên gọi là kiểu **chuỗi** (`str`) nên **không thể đổi dấu bằng `-`**. Vì vậy ta tận dụng **tính ổn định (stability)** của thuật toán Timsort trong `sorted()` và xếp làm **hai lượt**:

- **Lượt 1 (tiêu chí phụ — trước):** xếp tăng dần theo **mã** (`key=lambda d: d[0]`).
- **Lượt 2 (tiêu chí chính — sau):** xếp giảm dần theo **tên** (`key=lambda d: d[1], reverse=True`).

**Vì sao phải làm lượt 1 trước, lượt 2 sau?**
Tính ổn định đảm bảo rằng ở lượt 2, khi hai phần tử có cùng khóa chính (cùng tên), thứ tự tương đối của chúng từ lượt 1 (mã tăng dần) được giữ nguyên.

### Chạy tay hai lượt trên 6 tài xế hợp lệ của kịch bản

Đầu vào ban đầu:
`[("TX204", "Minh"), ("TX117", "Khang"), ("TX309", "Long"), ("TX150", "Minh"), ("TX221", "Tâm"), ("TX098", "Hưng")]`

| Lượt | Khóa | Thứ tự sau lượt |
|---|---|---|
| Lượt 1 | `key=lambda d: d[0]` (mã tăng dần) | `TX098 (Hưng)`, `TX117 (Khang)`, `TX150 (Minh)`, `TX204 (Minh)`, `TX221 (Tâm)`, `TX309 (Long)` |
| Lượt 2 | `key=lambda d: d[1], reverse=True` (tên giảm dần) | `TX221 (Tâm)`, `TX150 (Minh)`, `TX204 (Minh)`, `TX309 (Long)`, `TX117 (Khang)`, `TX098 (Hưng)` |

Kết quả mã: `['TX221', 'TX150', 'TX204', 'TX309', 'TX117', 'TX098']`.

### Kết quả sai nếu dùng `reverse=True` với khóa `(tên, mã)`

Nếu viết `sorted(drivers, key=lambda d: (d[1], d[0]), reverse=True)`, cả `tên` lẫn `mã` đều bị đảo ngược giảm dần:
`['TX221', 'TX204', 'TX150', 'TX309', 'TX117', 'TX098']`

Ở đây hai tài xế tên **Minh** bị sai thứ tự: `TX204` đứng trước `TX150` (đúng phải là `TX150` trước `TX204`).

## 4. Giải thuật `board` và lưu đồ

### Các bước giải thuật

- **B1:** Chuẩn hóa quy tắc `rule_norm = normalize(rule)`.
- **B2:** Nếu `rule_norm` không thuộc `RULES = ("thi đua", "danh bạ")`, trả về `[f"Quy tắc không hợp lệ: {rule}"]` và kết thúc.
- **B3:** Gọi `good, skipped = valid_drivers(drivers)` để tách bản ghi hợp lệ và các thông báo bỏ qua (giữ thứ tự ban đầu).
- **B4:** Nếu `k <= 0`, gán `top = []`; ngược lại, sắp xếp `good` theo `rule_norm` (1 lượt cho `"thi đua"`, 2 lượt cho `"danh bạ"`) rồi cắt tối đa `k` phần tử đầu: `top = _sort_drivers(good, rule_norm)[:k]`.
- **B5:** Định dạng từng phần tử trong `top` thành `"{index}. {code} {name} {score} điểm, {trips} chuyến"` với `index` bắt đầu từ `1`.
- **B6:** Trả về `lines + skipped`.

### Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu: board(drivers, rule, k)"] --> B["B1: rule_norm = normalize(rule)"]
    B --> C{"B2: rule_norm trong RULES?"}
    C -- Không --> D["Trả về ['Quy tắc không hợp lệ: ' + rule]"]
    C -- Có --> E["B3: good, skipped = valid_drivers(drivers)"]
    E --> F{"B4: k <= 0?"}
    F -- Có --> G["top = []"]
    F -- Không --> H["top = _sort_drivers(good, rule_norm)[:k]"]
    G --> I["B5: Định dạng các dòng top"]
    H --> I
    I --> J["B6: Trả về lines + skipped"]
```

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `rank_drivers(DRIVERS, "thi đua")` (Bẫy 1: ba tầng bằng nhau) | `['TX098', 'TX117', 'TX150', 'TX204', 'TX309', 'TX221']` | `['TX098', 'TX117', 'TX150', 'TX204', 'TX309', 'TX221']` |
| `rank_drivers(DRIVERS, "danh bạ")` (Bẫy 2: chiều giảm chuỗi, mã tăng) | `['TX221', 'TX150', 'TX204', 'TX309', 'TX117', 'TX098']` | `['TX221', 'TX150', 'TX204', 'TX309', 'TX117', 'TX098']` |
| `valid_drivers(DRIVERS + [('TX999', 'Phúc', 30, 5.5), ('TX888', 'Quân', -2, 4.0)])` (Bẫy 3: bản ghi lỗi) | `6` hợp lệ, skipped = `['Bỏ qua TX999: điểm 5.5', 'Bỏ qua TX888: số chuyến -2']` | Khớp (`test_ban_ghi_loi_va_k_bien` pass) |
| `board(DRIVERS, " THI ĐUA ", 2)` và `board(DRIVERS, "doanh thu", 3)` (Bẫy 4: chuẩn hóa & quy tắc sai) | `['1. TX098 Hưng 4.9 điểm, 61 chuyến', '2. TX117 Khang 4.9 điểm, 61 chuyến']` và `['Quy tắc không hợp lệ: doanh thu']` | Khớp (`test_dong_hien_thi_va_quy_tac_sai` pass) |
| `board(data, "thi đua", 0)` và `len(board(data, "thi đua", 99))` (Bẫy 4: `k` ở biên) | Chỉ các dòng `Bỏ qua ...` (0 dòng xếp hạng); `len == 8` (6 hợp lệ + 2 lỗi) | Khớp (`test_ban_ghi_loi_va_k_bien` pass) |
| `rank_drivers(data, "danh bạ")` với `data` 5.000 tài xế (Bẫy 5: không sửa gốc & hiệu năng) | List gốc không đổi; chạy `< 1s`, khớp thứ tự chuẩn | Khớp (`6 passed in 0.02s`) |

## 6. Độ phức tạp

Gọi $n$ là số lượng tài xế trong `drivers`:

| Hàm / Quy tắc | Thời gian | Bộ nhớ phụ | Giải thích |
|---|---|---|---|
| `valid_drivers` | $O(n)$ | $O(n)$ | Duyệt một lượt qua $n$ phần tử, tạo hai list `good` và `skipped` |
| `rank_drivers` — `"thi đua"` | $O(n \log n)$ | $O(n)$ | Một lượt `sorted()` (Timsort) và tạo list mã trả về |
| `rank_drivers` — `"danh bạ"` | $O(n \log n)$ | $O(n)$ | Hai lượt `sorted()` liên tiếp ($2 \cdot O(n \log n) = O(n \log n)$) và tạo list mã trả về |
| `board` | $O(n \log n)$ | $O(n)$ | Lọc $O(n)$ + sắp xếp tối đa $n$ phần tử hợp lệ $O(n \log n)$ + định dạng tối đa $\min(k, n)$ dòng |
