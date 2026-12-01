"""Áp dụng giảm giá hàng loạt cho gian hàng trên Shopee."""

MIN_PERCENT = 1
MAX_PERCENT = 90
FLOOR_PRICE = 1000          # giá sàn 1.000đ
ROUND_UNIT = 1000           # làm tròn đến nghìn đồng


def discounted_price(price, percent):
    """Trả về giá sau khi giảm percent%: làm tròn xuống đến nghìn đồng, không thấp hơn 1.000đ (xem đề, mục 2.1)."""
    # Kiểm tra ở đầu hàm, trước mọi phép tính: O(1) mỗi lần gọi.
    if not MIN_PERCENT <= percent <= MAX_PERCENT:
        raise ValueError("Phần trăm giảm phải từ 1 đến 90.")

    # Chỉ dùng số nguyên: price * (100 - percent) / 100 rồi làm tròn xuống đến nghìn
    # gộp thành một phép chia lấy phần nguyên cho 100 * 1000 = 100.000.
    # // luôn làm tròn xuống (không phải làm tròn gần nhất), không có sai số float.
    rounded = price * (100 - percent) // (100 * ROUND_UNIT) * ROUND_UNIT

    # Giá sàn: nếu làm tròn ra 0đ thì nâng lên 1.000đ.
    return max(rounded, FLOOR_PRICE)


def apply_discount_in_place(prices, percent):
    """Giảm giá ngay trên list prices, không tạo list mới, không trả về gì (xem đề, mục 2.2)."""
    # Duyệt theo chỉ số và ghi đè từng ô của chính list prices:
    # thời gian O(n), bộ nhớ phụ O(1) (chỉ biến index, không tạo list nào).
    # range() là đối tượng lười, không sinh ra list n phần tử.
    for index in range(len(prices)):
        prices[index] = discounted_price(prices[index], percent)
    # Không return gì: hàm trả về None, giống list.sort().


def discounted_copy(prices, percent):
    """Trả về list mới chứa giá sau giảm; list prices giữ nguyên (xem đề, mục 2.3)."""
    # List comprehension tạo một list MỚI (không phải result = prices),
    # nên list gốc không bị sửa. Thời gian O(n), bộ nhớ phụ O(n) cho list kết quả.
    # Duyệt theo đúng thứ tự, không sắp xếp, để giá cũ/mới cùng một dòng.
    return [discounted_price(price, percent) for price in prices]


def total_after_discount(prices, percent):
    """Trả về tổng tiền nếu mua mỗi sản phẩm một cái sau khi giảm, không tạo list nào (xem đề, mục 2.4)."""
    # Cộng dồn vào một biến số nguyên: thời gian O(n), bộ nhớ phụ O(1).
    total = 0
    for price in prices:
        total += discounted_price(price, percent)
    return total


if __name__ == "__main__":
    prices = [259000, 99000, 1490000, 1500]
    print("Giá 259.000đ giảm 15%:", discounted_price(259000, 15))
    preview = discounted_copy(prices, 15)
    print("Xem trước:", preview, "| giá gốc:", prices)
    print("Tổng nếu mua mỗi món một cái:", total_after_discount(prices, 15))
    print("Áp dụng tại chỗ trả về:", apply_discount_in_place(prices, 15))
    print("Giá sau khi áp dụng:", prices)
    print("Gian hàng trống:", discounted_copy([], 15), total_after_discount([], 15))
    try:
        discounted_copy(prices, 95)
    except ValueError as error:
        print("Giảm 95%:", error)
