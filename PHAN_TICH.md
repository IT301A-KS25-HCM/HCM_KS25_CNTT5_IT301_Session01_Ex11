# Phân tích và thiết kế: giảm giá hàng loạt

Ký hiệu: `n` = số sản phẩm trong gian hàng (độ dài list `prices`).

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về / báo lỗi trong các bẫy |
|---|---|---|---|
| `discounted_price(price, percent)` | `price: int` (đồng, > 0), `percent: int` | `int`: giá sau giảm, làm tròn xuống đến nghìn, ≥ 1.000. VD `(259000, 15)` → `220000` | **Bẫy 1**: `percent` = 0, 91, 95, -5 → `ValueError("Phần trăm giảm phải từ 1 đến 90.")`. **Bẫy 2**: `(99000, 15)` → 84.150 → `84000` (xuống, không phải gần nhất). **Bẫy 3**: `(1500, 15)` → 1.275 → `1000`; nếu làm tròn ra `0` thì nâng lên `1000` |
| `apply_discount_in_place(prices, percent)` | `prices: list[int]`, `percent: int` | `None`; chính list `prices` bị ghi đè thành giá mới, vẫn là cùng một đối tượng | **Bẫy 1**: `ValueError`, list **không bị sửa ô nào** (xem mục 5). **Bẫy 5**: luôn trả `None` → không được viết `prices = apply_discount_in_place(...)`. List rỗng `[]` → trả `None`, list vẫn `[]` |
| `discounted_copy(prices, percent)` | `prices: list[int]`, `percent: int` | `list[int]` **mới**, cùng độ dài, cùng thứ tự; `prices` giữ nguyên. VD → `[220000, 84000, 1266000, 1000]` | **Bẫy 1**: `ValueError`. **Bẫy 4**: list gốc vẫn `[259000, 99000, 1490000, 1500]` vì kết quả là list mới chứ không phải `result = prices`. `[]` → `[]` |
| `total_after_discount(prices, percent)` | `prices: list[int]`, `percent: int` | `int`: tổng giá sau giảm. VD → `1571000` | **Bẫy 1**: `ValueError`. `[]` → `0` |

Ghi chú: vì việc kiểm tra `percent` nằm trong `discounted_price`, với gian hàng trống ba hàm xử lý list không gọi `discounted_price` lần nào nên không báo lỗi khi `percent` sai. Điều này vô hại (không có giá nào bị đổi) và đúng yêu cầu "gian hàng trống thì cả bốn hàm đều chạy bình thường".

## 2. Công thức làm tròn xuống đến nghìn đồng

Chỉ dùng phép tính số nguyên (`//` là chia lấy phần nguyên, luôn làm tròn **xuống** với số dương):

```
giá_giảm    = price * (100 - percent) // 100        # bỏ phần lẻ dưới 1 đồng
làm_tròn    = giá_giảm // 1000 * 1000               # bỏ phần lẻ dưới 1.000 đồng
# Gộp lại (floor(floor(x/100)/1000) = floor(x/100000)):
làm_tròn    = price * (100 - percent) // 100_000 * 1000
kết_quả     = max(làm_tròn, 1000)                   # giá sàn
```

Không dùng `float` hay `round()`: `round()` làm tròn gần nhất (sai Bẫy 2) và số thực có thể sai số (VD `0.85 * 99000` không chính xác tuyệt đối).

| Giá gốc | Giảm 15%: `price * 85` | `// 100_000` | `* 1000` → `max(…, 1000)` |
|---|---|---|---|
| 259.000 | 22.015.000 (tức 220.150đ) | 220 | **220.000** |
| 99.000 | 8.415.000 (tức 84.150đ) | 84 | **84.000** |
| 1.500 | 127.500 (tức 1.275đ) | 1 | **1.000** (đã ≥ giá sàn) |

Kiểm tra thêm: 1.490.000 → 126.650.000 // 100.000 = 1266 → 1.266.000; 1.000.000 giảm 90% → 10.000.000 // 100.000 = 100 → 100.000. Trường hợp chạm giá sàn: 900đ giảm 15% → 76.500 // 100.000 = 0 → `max(0, 1000)` = **1.000**.

## 3. Hình các list trong bộ nhớ sau mỗi hàm

Ví dụ với `prices = [259000, 99000, 1490000, 1500]`, giảm 15%.

**`discounted_copy` — 2 list**

```
preview = discounted_copy(prices, 15)

prices  ──►  List A: [259000, 99000, 1490000, 1500]   (giữ nguyên)
preview ──►  List B: [220000,  84000, 1266000, 1000]   (list mới)
```

Sai lầm Bẫy 4 (`result = prices` rồi sửa `result`) chỉ có **1 list** với hai tên cùng trỏ tới, nên giá gốc bị hỏng:

```
prices ──┐
         ├──►  List A: [220000, 84000, 1266000, 1000]   (giá gốc mất!)
result ──┘
```

**`apply_discount_in_place` — 1 list**

```
apply_discount_in_place(prices, 15)      # trả về None

prices ──►  List A: [220000, 84000, 1266000, 1000]   (chính list cũ, bị ghi đè từng ô)
```

Sai lầm Bẫy 5 (`prices = apply_discount_in_place(prices, 15)`):

```
prices ──►  None
            List A: [220000, ...]   ← không còn tên nào trỏ tới, bị thu hồi → mất bảng giá
```

**`total_after_discount` — vẫn chỉ 1 list (không tạo list mới)**

```
total = total_after_discount(prices, 15)

prices ──►  List A: [259000, 99000, 1490000, 1500]   (giữ nguyên)
total  ──►  1571000                                   (một số nguyên, không phải list)
```

## 4. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `discounted_price` | O(1) | O(1) |
| `apply_discount_in_place` | O(n) | O(1) — chỉ biến `index`; `range` không sinh list |
| `discounted_copy` | O(n) | O(n) — list kết quả n phần tử |
| `total_after_discount` | O(n) | O(1) — chỉ biến `total` |

Không hàm nào sắp xếp (sắp xếp sẽ là O(n log n) và làm lệch dòng giá cũ/mới).

Với gian hàng 200.000 sản phẩm, **chỉ `discounted_copy`** tạo thêm 200.000 phần tử (đúng như màn hình Xem trước cần: hai bảng giá cạnh nhau).

**Vì sao màn hình "Áp dụng" không dùng `discounted_copy` rồi gán đè:**

- `prices = discounted_copy(prices, percent)` phải cấp phát cả một list 200.000 phần tử mới, trong lúc tạo thì list cũ và list mới cùng tồn tại → đỉnh bộ nhớ gấp đôi, trái yêu cầu "không được tạo thêm list nào".
- Phép gán chỉ đổi biến `prices` **cục bộ** sang list mới; mọi nơi khác đang giữ list của gian hàng (biến bên ngoài, dữ liệu gian hàng) vẫn trỏ tới list cũ chưa giảm giá. Áp dụng tại chỗ sửa chính đối tượng đó nên mọi tham chiếu đều thấy giá mới.
- Thời gian vẫn O(n) như nhau, nên dùng bản sao không được lợi gì mà chỉ tốn thêm O(n) bộ nhớ.

## 5. Số lần kiểm tra percent; list có bị giảm giá dở dang không

**Số lần kiểm tra:** `discounted_copy` gọi `discounted_price` một lần cho mỗi sản phẩm, nên với 200.000 sản phẩm phép kiểm tra `1 <= percent <= 90` chạy **200.000 lần** (khi `percent` hợp lệ).

**Có đổi Big-O không:** Không. Mỗi lần kiểm tra là O(1) (hai phép so sánh), tổng cộng thêm c·n bước → thời gian vẫn O(n), chỉ hệ số hằng tăng nhẹ. Bộ nhớ phụ không đổi. Đổi lại, quy tắc kiểm tra và làm tròn chỉ viết ở một chỗ.

**Phần trăm sai có để lại list bị giảm một nửa không:** **Không.** `percent` giống nhau cho mọi sản phẩm, và `discounted_price` kiểm tra nó **trước** khi tính. Vì vậy ở phần tử đầu tiên (`index = 0`), `discounted_price` đã ném `ValueError` trước khi trả về giá trị; phép gán `prices[0] = ...` chưa kịp chạy. Hàm dừng ngay, nên không ô nào bị ghi — list giữ nguyên hoàn toàn (đã chạy thử: giảm 95% trên `[259000, 99000, 1500]` → lỗi, list vẫn `[259000, 99000, 1500]`).

Nếu kiểm tra phụ thuộc vào từng phần tử (VD chỉ báo lỗi khi gặp giá âm ở giữa list), cách sửa tại chỗ có thể để lại list giảm giá dở dang; khi đó cần kiểm tra toàn bộ dữ liệu trước rồi mới ghi.
