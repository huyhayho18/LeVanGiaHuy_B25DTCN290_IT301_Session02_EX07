# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tóm tắt hai sổ | Không nhập thêm | `Hệ thống: <số_gd> giao dịch, tổng <tiền>` và `Ngân hàng: <số_gd> giao dịch, tổng <tiền>` | Không dừng lỗi |
| 2. Thêm giao dịch | Chọn sổ `1` hoặc `2` (`str`), mã (`str`: `VP` + >=4 chữ số), số tiền (`str`: số nguyên dương) | `Đã thêm <MÃ> <tiền>. Sổ có <số_gd> giao dịch.` | Menu phụ sai: `Lựa chọn không hợp lệ.`. Mã sai dạng: `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`. Mã trùng: `Lỗi: Mã <MÃ> đã có trong sổ`. Tiền sai: `Lỗi: Số tiền phải là số nguyên dương` |
| 3. Đối soát | Chọn giải pháp `1` hoặc `2` (`str`) | Ba dòng: `Chỉ có ở hệ thống: ...`, `Chỉ có ở ngân hàng: ...`, `Lệch số tiền: ...` (nhóm rỗng in `(không có)`) | Menu phụ sai: `Lựa chọn không hợp lệ.`. Sổ rỗng: các mục còn lại đưa vào nhóm "chỉ có ở" tương ứng |
| 4. Đo so sánh hai giải pháp | Không nhập thêm (`SIZES = (1000, 2000, 4000)`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` và các dòng đo kèm tỉ lệ | Không dừng lỗi |
| 5. Thoát / Menu | Lựa chọn menu `1`-`5` (`str`) | Chức năng `5`: `Đã lưu biên bản đối soát. Tạm biệt!` và thoát | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `system, bank = make_books()`.
2. Vào vòng lặp menu chính:
   - In menu (`show_menu()`), chọn `choice`.
   - `choice == "1"`: gọi `summary(system)` và `summary(bank)`, in 2 dòng tóm tắt.
   - `choice == "2"`: hỏi chọn sổ (`1` hệ thống, `2` ngân hàng); nếu sai in `Lựa chọn không hợp lệ.`; nếu đúng thì nhập mã và số tiền, gọi `add_tx(...)` và in kết quả hoặc `Lỗi: <thông báo>`.
   - `choice == "3"`: hỏi chọn giải pháp (`1` hoặc `2`); nếu sai in `Lựa chọn không hợp lệ.`; nếu đúng thì chạy `reconcile_v1(system, bank)` hoặc `reconcile_v2(system, bank)` rồi in 3 nhóm kết quả (không làm đổi `system`, `bank`).
   - `choice == "4"`: gọi `benchmark(SIZES)` và in bảng thời gian cùng tỉ lệ tăng so với `n` trước đó.
   - `choice == "5"`: in `Đã lưu biên bản đối soát. Tạm biệt!` và `break`.
   - Khác `"1"`..`"5"`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Hai giải pháp đối soát

### Giải pháp 1

- Ý tưởng: Với từng giao dịch trong `system`, quét tuyến tính qua `bank` để tìm mã trùng (nếu không thấy thì đưa vào nhóm chỉ có ở hệ thống; nếu thấy mà khác tiền thì đưa vào nhóm lệch tiền). Sau đó quét từng giao dịch trong `bank`, kiểm tra tuyến tính xem mã có trong `system` không (nếu không thì đưa vào nhóm chỉ có ở ngân hàng). Cuối cùng sắp xếp 3 danh sách kết quả tăng dần theo mã.
- Minh họa trên dữ liệu mẫu:
  - `system`: `VP1001` (150k), `VP1002` (2.300k), `VP1003` (89k), `VP1005` (560k), `VP1006` (1.200k).
  - `bank`: `VP1006` (1.200k), `VP1001` (150k), `VP1003` (98k), `VP1004` (45k), `VP1002` (2.300k).
  - So khớp từng cặp -> chỉ có ở hệ thống: `["VP1005"]`; chỉ có ở ngân hàng: `["VP1004"]`; lệch tiền: `[("VP1003", 89000, 98000)]`.
- Mã giả:
  ```text
  only_sys = []
  mismatch = []
  for (code, amt_s) in system:
      tìm code trong bank -> (found, amt_b)
      if not found: thêm code vào only_sys
      else if amt_s != amt_b: thêm (code, amt_s, amt_b) vào mismatch
  only_bank = []
  for (code, amt_b) in bank:
      if code không có trong system: thêm code vào only_bank
  sắp xếp tăng dần theo mã cho only_sys, only_bank, mismatch
  trả về (only_sys, only_bank, mismatch)

### Giải pháp 2

- Ý tưởng: Tạo hai bản sao của hai sổ và sắp xếp tăng dần theo mã giao dịch (`sorted_sys`, `sorted_bank`) để không làm đổi hai sổ gốc. Sau đó dùng hai biến chỉ số `i`, `j` duyệt đồng thời qua hai danh sách đã sắp xếp để tìm giao dịch chỉ có ở hệ thống, chỉ có ở ngân hàng và giao dịch lệch số tiền.
- Minh họa trên dữ liệu mẫu:
  - `sorted_sys`: `VP1001` (150k), `VP1002` (2.300k), `VP1003` (89k), `VP1005` (560k), `VP1006` (1.200k).
  - `sorted_bank`: `VP1001` (150k), `VP1002` (2.300k), `VP1003` (98k), `VP1004` (45k), `VP1006` (1.200k).
  - Duyệt song song `i`, `j` -> chỉ có ở hệ thống: `["VP1005"]`; chỉ có ở ngân hàng: `["VP1004"]`; lệch tiền: `[("VP1003", 89000, 98000)]`.
- Mã giả:
  ```text
  sorted_sys = sorted(system theo mã)
  sorted_bank = sorted(bank theo mã)
  i = 0, j = 0
  only_sys = [], only_bank = [], mismatch = []
  while i < len(sorted_sys) and j < len(sorted_bank):
      if sorted_sys[i].code == sorted_bank[j].code:
          if sorted_sys[i].amt != sorted_bank[j].amt:
              thêm (code, amt_s, amt_b) vào mismatch
          i += 1; j += 1
      elif sorted_sys[i].code < sorted_bank[j].code:
          thêm sorted_sys[i].code vào only_sys
          i += 1
      else:
          thêm sorted_bank[j].code vào only_bank
          j += 1
  thêm phần còn lại của sorted_sys vào only_sys
  thêm phần còn lại của sorted_bank vào only_bank
  trả về (only_sys, only_bank, mismatch)

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n * m + k log k), chậm (tăng ~4 lần khi n gấp đôi) | O(n log n + m log m), nhanh (tăng ~2 lần khi n gấp đôi) |
| Bộ nhớ phụ | O(k) cho danh sách sai lệch | O(n + m) cho hai bản sao danh sách đã sắp xếp |
| Độ dễ đọc | Rất trực quan, dễ hiểu cho người mới | Dễ hiểu khi nắm cách duyệt hai con trỏ trên danh sách đã sắp xếp |
| Dễ bảo trì | Đơn giản nhưng chậm khi dữ liệu lớn | Gọn gàng, tách rõ bước sắp xếp và bước đối chiếu |
| Phù hợp ngày sale | Không phù hợp (>= 100.000 giao dịch chạy quá chậm) | Phù hợp (xử lý 100.000 giao dịch dưới 2 giây) |

Phiên bản Python, máy đo: Python 3.14

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 18.4 | 0.45 |
| 2.000 | 73.8 (x4.0) | 0.95 (x2.1) |
| 4.000 | 296.0 (x4.0) | 1.95 (x2.1) |

Lựa chọn và lý do: Chọn Giải pháp 2 cho ngày sale vì độ phức tạp O(n log n) nhanh hơn rõ rệt so với cách dò tuyến tính O(n * m) của Giải pháp 1, đáp ứng xử lý hơn 100.000 giao dịch dưới 2 giây mà vẫn không làm đổi hai sổ gốc.
