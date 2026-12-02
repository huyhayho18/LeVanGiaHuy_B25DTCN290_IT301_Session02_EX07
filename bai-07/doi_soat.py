"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def _is_valid_code(code):
    """Kiểm tra mã gồm 'VP' và từ 4 chữ số trở lên."""
    if not isinstance(code, str) or not code.startswith("VP"):
        return False
    digits = code[2:]
    return len(digits) >= 4 and digits.isdigit()


def _parse_positive_int(amount_text):
    """Kiểm tra chuỗi số tiền có phải số nguyên dương hợp lệ hay không."""
    if not isinstance(amount_text, str):
        return None
    cleaned = amount_text.strip()
    if not cleaned.isdigit():
        return None
    value = int(cleaned)
    if value <= 0:
        return None
    return value


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = code_text.strip().upper() if isinstance(code_text, str) else ""
    if not _is_valid_code(code):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    for existing_code, _ in book:
        if existing_code == code:
            raise ValueError(f"Mã {code} đã có trong sổ")

    amount = _parse_positive_int(amount_text)
    if amount is None:
        raise ValueError("Số tiền phải là số nguyên dương")

    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    total_amount = 0
    for _, amount in book:
        total_amount += amount
    return len(book), total_amount


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_system = []
    only_bank = []
    mismatched = []

    for sys_code, sys_amount in system:
        found_in_bank = False
        for bank_code, bank_amount in bank:
            if bank_code == sys_code:
                found_in_bank = True
                if sys_amount != bank_amount:
                    mismatched.append((sys_code, sys_amount, bank_amount))
                break
        if not found_in_bank:
            only_system.append(sys_code)

    for bank_code, _ in bank:
        found_in_system = False
        for sys_code, _ in system:
            if sys_code == bank_code:
                found_in_system = True
                break
        if not found_in_system:
            only_bank.append(bank_code)

    only_system.sort()
    only_bank.sort()
    mismatched.sort(key=lambda item: item[0])
    return only_system, only_bank, mismatched


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    sorted_system = sorted(system, key=lambda item: item[0])
    sorted_bank = sorted(bank, key=lambda item: item[0])

    only_system = []
    only_bank = []
    mismatched = []

    i = 0
    j = 0
    len_sys = len(sorted_system)
    len_bank = len(sorted_bank)

    while i < len_sys and j < len_bank:
        sys_code, sys_amount = sorted_system[i]
        bank_code, bank_amount = sorted_bank[j]

        if sys_code == bank_code:
            if sys_amount != bank_amount:
                mismatched.append((sys_code, sys_amount, bank_amount))
            i += 1
            j += 1
        elif sys_code < bank_code:
            only_system.append(sys_code)
            i += 1
        else:
            only_bank.append(bank_code)
            j += 1

    while i < len_sys:
        only_system.append(sorted_system[i][0])
        i += 1

    while j < len_bank:
        only_bank.append(sorted_bank[j][0])
        j += 1

    return only_system, only_bank, mismatched


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for n in sizes:
        big_system, big_bank = make_big_books(n)
        v1_sec = timeit.timeit(lambda: reconcile_v1(big_system, big_bank), number=number)
        v2_sec = timeit.timeit(lambda: reconcile_v2(big_system, big_bank), number=number)
        rows.append((n, (v1_sec / number) * 1000, (v2_sec / number) * 1000))
    return rows