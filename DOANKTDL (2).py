# Chương trình quản lý bếp và thực đơn nhà hàng (có khai thác luật kết hợp Apriori)
# Chạy: python DOANKTDL.py   (menu)   hoặc   python DOANKTDL.py --demo   (chạy thử)
import json
import math
import os
import sys
from itertools import combinations

# ===== DỮ LIỆU MẪU =====
# nguyên liệu: tên -> (đơn vị, giá mỗi đơn vị)
ING = {
    "thịt bò": ("g", 270), "bánh phở": ("g", 22), "xương bò": ("g", 90),
    "hành lá": ("g", 40), "hành tây": ("g", 25), "gừng": ("g", 45),
    "thịt ba chỉ": ("g", 140), "thịt heo xay": ("g", 120), "sườn heo": ("g", 150),
    "bún": ("g", 18), "gạo": ("g", 22), "trứng": ("quả", 3500), "tôm": ("g", 230),
    "cá lóc": ("g", 110), "cà chua": ("g", 30), "dưa leo": ("g", 20),
    "rau muống": ("g", 20), "tỏi": ("g", 70), "nước mắm": ("ml", 45),
    "đường": ("g", 22), "dầu ăn": ("ml", 35), "ớt": ("g", 60), "chanh": ("quả", 2000),
    "sả": ("g", 35), "đậu hũ": ("g", 35), "giá đỗ": ("g", 25),
    "bánh tráng": ("cái", 1500), "rau thơm": ("g", 50), "sữa đặc": ("ml", 40),
    "cà phê": ("g", 250), "chuối": ("g", 25), "nước cốt dừa": ("ml", 60),
}
NHOM = ["Khai vị", "Món chính", "Món phụ", "Canh", "Tráng miệng", "Đồ uống"]
# món ăn: (mã, tên, nhóm, nguyên liệu cho 1 phần)
MON = [
    (1, "Phở bò", "Món chính", {"thịt bò": 80, "bánh phở": 150, "xương bò": 150, "hành lá": 10, "hành tây": 20, "gừng": 5, "nước mắm": 10, "giá đỗ": 30, "rau thơm": 5}),
    (2, "Bún chả", "Món chính", {"thịt ba chỉ": 100, "thịt heo xay": 60, "bún": 200, "nước mắm": 20, "đường": 10, "tỏi": 5, "rau thơm": 20, "dưa leo": 30, "chanh": 0.25, "ớt": 3}),
    (3, "Cơm tấm sườn", "Món chính", {"gạo": 150, "sườn heo": 150, "trứng": 1, "dưa leo": 30, "cà chua": 30, "nước mắm": 15, "đường": 10, "tỏi": 5, "dầu ăn": 10, "hành lá": 5}),
    (4, "Thịt kho trứng", "Món chính", {"thịt ba chỉ": 150, "trứng": 1, "nước mắm": 20, "đường": 15, "hành tây": 15, "tỏi": 5, "ớt": 2}),
    (5, "Tôm xào sả ớt", "Món chính", {"tôm": 150, "sả": 15, "ớt": 5, "tỏi": 5, "nước mắm": 10, "dầu ăn": 10}),
    (6, "Gỏi cuốn tôm thịt", "Khai vị", {"bánh tráng": 3, "tôm": 60, "thịt ba chỉ": 40, "bún": 50, "rau thơm": 15, "giá đỗ": 20, "nước mắm": 10, "đường": 5, "tỏi": 3, "ớt": 2}),
    (7, "Canh chua cá lóc", "Canh", {"cá lóc": 120, "cà chua": 50, "giá đỗ": 30, "rau thơm": 5, "nước mắm": 10, "đường": 5, "ớt": 3, "hành lá": 5, "tỏi": 3}),
    (8, "Rau muống xào tỏi", "Món phụ", {"rau muống": 200, "tỏi": 15, "dầu ăn": 10, "nước mắm": 5}),
    (9, "Đậu hũ sốt cà chua", "Món phụ", {"đậu hũ": 150, "cà chua": 100, "hành lá": 10, "nước mắm": 10, "đường": 5, "dầu ăn": 10}),
    (10, "Chè chuối", "Tráng miệng", {"chuối": 150, "nước cốt dừa": 60, "đường": 20}),
    (11, "Cà phê sữa đá", "Đồ uống", {"cà phê": 20, "sữa đặc": 30}),
    (12, "Nước chanh sả", "Đồ uống", {"chanh": 1, "sả": 10, "đường": 20}),
]
MON_THEO_MA = {m[0]: m for m in MON}
# lịch sử đơn hàng mẫu: mỗi đơn là danh sách mã món khách đã gọi (dùng cho Apriori)
DON_MAU = [
    [1, 11], [1, 11], [1, 11], [1, 11], [1, 11], [1, 11],
    [1, 11, 10], [1, 11, 10], [1], [1],
    [2, 12], [2, 12], [2, 12], [2, 12],
    [2, 6], [2, 6], [2, 6], [2, 6, 12], [2, 6, 12],
    [3, 7, 12], [3, 7, 12], [3, 7, 12], [3, 7, 12], [3, 8], [3, 8], [3], [3],
    [4, 8, 7], [4, 8, 7], [4, 8, 7], [4, 8],
    [5, 8], [5, 8], [5, 8, 11],
    [9, 4], [9, 4], [9],
    [11], [11], [10, 3, 12],
]
VON_MUC_TIEU = 0.32   # tỉ lệ vốn mục tiêu, dùng để tính giá bán gợi ý
VON_TOI_DA = 0.35     # tỉ lệ vốn vượt mức này thì cảnh báo nên tăng giá
MIN_SUP = 0.1         # ngưỡng support mặc định của Apriori
MIN_CONF = 0.5        # ngưỡng confidence mặc định
FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bep_data.json")
# dữ liệu đang dùng (các hàm bên dưới đọc và sửa trực tiếp các biến này)
kho = set()        # nguyên liệu đang có trong kho
thuc_don = {}      # mã món -> {"price": giá bán, "qty": số phần mỗi ngày}
gia_moi = {}       # giá nguyên liệu do người dùng sửa (ghi đè giá mẫu)
don_hang = [list(d) for d in DON_MAU]   # lịch sử đơn hàng

# ===== ĐỌC / GHI FILE JSON =====
# Trạng thái chương trình gồm 4 phần: kho, thực đơn, giá nguyên liệu, đơn hàng.
# Lưu vào file bep_data.json cùng thư mục với file .py, mỗi lần chọn xong 1 chức năng hoặc khi thoát.
# Cấu trúc file:
#   {"stock": ["bún", "gạo", ...],            <- kho (set đổi thành list đã sắp xếp)
#    "menu": {"1": {"price": 128000, "qty": 40}, ...},   <- thực đơn
#    "prices": {"tỏi": 80.0, ...},             <- giá nguyên liệu đã sửa
#    "orders": [[1, 11], [2, 12], ...]}        <- lịch sử đơn hàng
def doc_file():
    global kho, thuc_don, gia_moi, don_hang
    try:
        with open(FILE_DATA, encoding="utf-8") as f:
            d = json.load(f)
        kho = set(d.get("stock", []))   # list trong file -> set
        # JSON luôn lưu khóa dạng chuỗi nên phải đổi mã món về lại số nguyên
        thuc_don = {int(k): v for k, v in d.get("menu", {}).items()}
        gia_moi = d.get("prices", {})
        don_hang = d.get("orders", don_hang)   # file cũ chưa có "orders" thì giữ dữ liệu mẫu
    except (OSError, ValueError):
        pass  # chưa có file hoặc file hỏng thì dùng dữ liệu rỗng / mẫu
def ghi_file():
    # set không ghi trực tiếp vào JSON được nên đổi sang list đã sắp xếp
    d = {"stock": sorted(kho), "menu": thuc_don, "prices": gia_moi, "orders": don_hang}
    try:
        with open(FILE_DATA, "w", encoding="utf-8") as f:
            # ensure_ascii=False để giữ nguyên tiếng Việt có dấu, indent=2 cho dễ đọc
            json.dump(d, f, ensure_ascii=False, indent=2)
    except OSError as e:
        print("Không lưu được dữ liệu:", e)

# ===== TÍNH TOÁN =====
def gia_nl(ten):
    return gia_moi.get(ten, ING[ten][1])   # có giá sửa thì dùng, không thì dùng giá mẫu
def gia_von(ma):
    # giá vốn 1 phần = tổng (định lượng x giá) của các nguyên liệu trong công thức
    return sum(sl * gia_nl(ten) for ten, sl in MON_THEO_MA[ma][3].items())
def gia_goi_y(ma):
    # giá gợi ý = giá vốn / 0,32 rồi làm tròn đến 1.000đ (để tỉ lệ vốn khoảng 32%)
    # VD: Phở bò vốn 40.975đ -> 40.975 / 0,32 = 128.047 -> làm tròn 128.000đ
    return max(1000, round(gia_von(ma) / VON_MUC_TIEU / 1000) * 1000)
def tien(n):
    return f"{round(n):,}".replace(",", ".") + "đ"
def so_luong(n, dv):
    # đổi g, ml sang kg, lít khi từ 1000 trở lên; quả, cái thì làm tròn lên
    if dv == "g" and n >= 1000:
        return f"{n / 1000:.2f} kg"
    if dv == "ml" and n >= 1000:
        return f"{n / 1000:.2f} lít"
    if dv in ("quả", "cái"):
        return f"{math.ceil(n - 1e-9)} {dv}"
    return f"{n:.0f} {dv}"
def goi_y_mon(nhom=None, chi_du=False):
    # Tỉ lệ nguyên liệu có sẵn = (số nguyên liệu của món đang có trong kho / tổng số nguyên liệu của món) x 100
    # VD: Canh chua cá lóc có 9 nguyên liệu, kho có 5 -> 5/9 = 55,6% ~ 56%, thiếu 4 nguyên liệu
    kq = []
    for ma, ten, n, nl in MON:
        if nhom and n != nhom:
            continue
        thieu = [x for x in nl if x not in kho]
        if chi_du and thieu:
            continue
        pt = round((len(nl) - len(thieu)) / len(nl) * 100)
        kq.append((ma, pt, thieu))
    # sắp xếp: tỉ lệ có sẵn cao trước, bằng nhau thì món có tỉ lệ vốn thấp (lời hơn) trước
    kq.sort(key=lambda x: (-x[1], gia_von(x[0]) / gia_goi_y(x[0])))
    return kq
def can_chuan_bi():
    # cộng dồn nguyên liệu = định lượng 1 phần x số phần dự kiến, của tất cả món trong thực đơn
    can = {}
    for ma, m in thuc_don.items():
        for ten, sl in MON_THEO_MA[ma][3].items():
            can[ten] = can.get(ten, 0) + sl * m["qty"]
    return dict(sorted(can.items()))
def tong_ket():
    dt = sum(m["price"] * m["qty"] for m in thuc_don.values())
    von = sum(gia_von(ma) * m["qty"] for ma, m in thuc_don.items())
    return dt, von, dt - von   # doanh thu, tiền nguyên liệu, lãi gộp

# ===== THUẬT TOÁN APRIORI (KHAI THÁC LUẬT KẾT HỢP) =====
# Mục đích: từ lịch sử đơn hàng, tìm các món hay được gọi cùng nhau để gợi ý combo / món nên thêm vào thực đơn.
# support(A)       = số đơn có chứa A / tổng số đơn
# confidence(A->B) = support(A và B) / support(A)   (khách gọi A thì bao nhiêu % gọi thêm B)
# lift(A->B)       = confidence(A->B) / support(B)  (lift > 1: A và B thật sự hay đi cùng nhau)
def apriori(ds_don, min_sup):
    n = len(ds_don)
    don_set = [set(d) for d in ds_don]
    # bước 1: đếm từng món riêng lẻ, giữ lại món có support >= min_sup
    dem = {}
    for d in don_set:
        for m in d:
            k = frozenset([m])
            dem[k] = dem.get(k, 0) + 1
    hien_tai = {k: c / n for k, c in dem.items() if c / n >= min_sup - 1e-9}
    tan_suat = dict(hien_tai)   # tập phổ biến -> support
    size = 2
    # bước 2: ghép các tập phổ biến cỡ (size-1) thành ứng viên cỡ size, lọc theo min_sup, lặp đến khi hết
    while hien_tai:
        ds = list(hien_tai)
        ung_vien = set()
        for i in range(len(ds)):
            for j in range(i + 1, len(ds)):
                hop = ds[i] | ds[j]
                # tỉa: mọi tập con cỡ (size-1) của ứng viên đều phải phổ biến
                if len(hop) == size and all(frozenset(s) in hien_tai for s in combinations(hop, size - 1)):
                    ung_vien.add(hop)
        moi = {}
        for uv in ung_vien:
            c = sum(1 for d in don_set if uv <= d)
            if c / n >= min_sup - 1e-9:
                moi[uv] = c / n
        tan_suat.update(moi)
        hien_tai = moi
        size += 1
    return tan_suat
def tao_luat(tan_suat, min_conf):
    # với mỗi tập phổ biến, thử mọi cách tách thành vế trái A và vế phải B
    luat = []
    for tap, sup in tan_suat.items():
        if len(tap) < 2:
            continue
        for r in range(1, len(tap)):
            for ve_trai in combinations(tap, r):
                a = frozenset(ve_trai)
                b = tap - a
                conf = sup / tan_suat[a]
                if conf >= min_conf:
                    luat.append((a, b, sup, conf, tan_suat[b] and conf / tan_suat[b]))
    luat.sort(key=lambda x: (-x[4], -x[3]))   # lift cao trước, bằng nhau thì confidence cao trước
    return luat
def ten_nhom(tap):
    return " + ".join(MON_THEO_MA[m][1] for m in sorted(tap))

# ===== HIỂN THỊ =====
def in_goi_y(nhom=None, chi_du=False):
    ds = goi_y_mon(nhom, chi_du)
    if not kho:
        print("(Kho đang trống, hãy chọn nguyên liệu ở mục 1 để gợi ý chính xác hơn.)")
    if not ds:
        print("Không có món phù hợp.")
        return
    print(f"{'Mã':>3}  {'Món':<22}{'Nhóm':<13}{'Đủ':>5}  Thiếu")
    for ma, pt, thieu in ds:
        print(f"{ma:>3}  {MON_THEO_MA[ma][1]:<22}{MON_THEO_MA[ma][2]:<13}{pt:>4}%  {', '.join(thieu) if thieu else 'OK'}")
def in_thuc_don():
    if not thuc_don:
        print("Thực đơn đang trống.")
        return
    print(f"{'Mã':>3}  {'Món':<22}{'Giá bán':>10}{'Phần':>6}{'Giá vốn':>10}{'Tỉ lệ vốn':>11}")
    for ma, m in thuc_don.items():
        von = gia_von(ma)
        if m["price"]:
            # tỉ lệ vốn = giá vốn 1 phần / giá bán; trên 35% thì thêm cảnh báo
            # VD: Gỏi cuốn vốn 26.940đ, bán 20.000đ -> 134,7% -> cảnh báo
            tl = von / m["price"]
            ghi_chu = "  <- cao, nên tăng giá" if tl > VON_TOI_DA else ""
            chu = f"{tl * 100:.1f}%"
        else:
            chu, ghi_chu = "chưa có giá", ""
        print(f"{ma:>3}  {MON_THEO_MA[ma][1]:<22}{tien(m['price']):>10}{m['qty']:>6}{tien(von):>10}{chu:>11}{ghi_chu}")
    dt, von, lai = tong_ket()
    print("-" * 64)
    print("Doanh thu dự kiến :", tien(dt))
    print("Tiền nguyên liệu  :", tien(von))
    print("Lãi gộp           :", tien(lai) + (f" ({lai / dt * 100:.1f}%)" if dt else ""))
    co = {MON_THEO_MA[ma][2] for ma in thuc_don}
    chua = [n for n in NHOM if n not in co]
    print("Thực đơn chưa có  :", ", ".join(chua) if chua else "đủ cả sáu nhóm món")
def text_chuan_bi():
    dong = []
    for ten, sl in can_chuan_bi().items():
        them = "  (đã có trong kho)" if ten in kho else ""
        dong.append(f"- {ten}: {so_luong(sl, ING[ten][0])}{them}")
    return "\n".join(dong) if dong else "Chưa có gì cần chuẩn bị."
def in_apriori(min_sup, min_conf):
    tan_suat = apriori(don_hang, min_sup)
    nhieu = sorted([(s, t) for t, s in tan_suat.items() if len(t) >= 2], key=lambda x: -x[0])
    print(f"Số đơn phân tích: {len(don_hang)} | min support = {min_sup} | min confidence = {min_conf}")
    print("\n-- Các combo món hay được gọi cùng nhau --")
    if not nhieu:
        print("Không có combo nào đạt ngưỡng, thử giảm min support.")
    for s, t in nhieu[:10]:
        print(f"  {ten_nhom(t)}  (support {s * 100:.0f}%)")
    luat = tao_luat(tan_suat, min_conf)
    print("\n-- Luật kết hợp (xếp theo lift) --")
    for a, b, s, c, l in luat[:10]:
        print(f"  Gọi [{ten_nhom(a)}] -> gọi thêm [{ten_nhom(b)}]: support {s * 100:.0f}%, confidence {c * 100:.0f}%, lift {l:.2f}")
    # gợi ý thêm món: luật có vế trái nằm trong thực đơn nhưng vế phải chưa có trong thực đơn
    if thuc_don:
        print("\n-- Gợi ý món nên thêm vào thực đơn --")
        da_in = set()
        for a, b, s, c, l in luat:
            moi = b - set(thuc_don)
            if a <= set(thuc_don) and moi and l > 1 and ten_nhom(moi) not in da_in:
                da_in.add(ten_nhom(moi))
                print(f"  Thực đơn có [{ten_nhom(a)}] -> nên thêm [{ten_nhom(moi)}] (confidence {c * 100:.0f}%, lift {l:.2f})")
        if not da_in:
            print("  Chưa có gợi ý nào thêm.")

# ===== CÁC CHỨC NĂNG (NHẬP DỮ LIỆU) =====
def hoi(cau):
    try:
        return input(cau).strip()
    except EOFError:
        print()
        sys.exit()
def la_co(s):
    return s.lower() in ("c", "co", "có", "y")
def doc_so(text, toi_da):
    # tách chuỗi "1, 3, 5" thành danh sách số hợp lệ
    kq = []
    for p in text.replace(";", ",").split(","):
        p = p.strip()
        if p.isdigit() and 1 <= int(p) <= toi_da:
            kq.append(int(p))
    return kq
def chon_kho():
    ds = sorted(ING)
    for i, ten in enumerate(ds, 1):
        print(f"{i:>2}. [{'x' if ten in kho else ' '}] {ten}")
    print("Nhập các số cần BẬT/TẮT, cách nhau bằng dấu phẩy. Nhập 'xoa' để bỏ chọn hết, Enter để quay lại.")
    t = hoi("> ")
    if t.lower() == "xoa":
        kho.clear()
    for i in doc_so(t, len(ds)):
        kho.symmetric_difference_update({ds[i - 1]})  # có thì bỏ, chưa có thì thêm
    print(f"Kho hiện có {len(kho)} nguyên liệu.")
def chon_goi_y():
    print("Nhóm món: 0. Tất cả  " + "  ".join(f"{i}. {n}" for i, n in enumerate(NHOM, 1)))
    k = hoi("Chọn nhóm (Enter = tất cả): ")
    nhom = NHOM[int(k) - 1] if k.isdigit() and 1 <= int(k) <= len(NHOM) else None
    chi_du = la_co(hoi("Chỉ món đủ nguyên liệu? (c/k, Enter = không): "))
    in_goi_y(nhom, chi_du)
def them_mon():
    in_goi_y()
    k = hoi("Nhập mã món cần thêm (Enter = thôi): ")
    if not k.isdigit() or int(k) not in MON_THEO_MA:
        return
    ma = int(k)
    gy = gia_goi_y(ma)
    p = hoi(f"Giá bán (Enter = giá gợi ý {tien(gy)}): ")
    q = hoi("Số phần dự kiến mỗi ngày (Enter = 20): ")
    thuc_don[ma] = {"price": int(p) if p.isdigit() else gy, "qty": int(q) if q.isdigit() else 20}
    print("Đã thêm", MON_THEO_MA[ma][1])
def sua_thuc_don():
    in_thuc_don()
    if not thuc_don:
        return
    k = hoi("Nhập mã món để SỬA giá/số phần, hoặc 'x<mã>' để bỏ món (Enter = quay lại): ").lower()
    if k.startswith("x") and k[1:].isdigit() and int(k[1:]) in thuc_don:
        del thuc_don[int(k[1:])]
        print("Đã bỏ món.")
    elif k.isdigit() and int(k) in thuc_don:
        m = thuc_don[int(k)]
        p = hoi(f"Giá bán mới (hiện {m['price']}, Enter = giữ, 'g' = giá gợi ý): ").lower()
        if p == "g":
            m["price"] = gia_goi_y(int(k))
        elif p.isdigit():
            m["price"] = int(p)
        q = hoi(f"Số phần mới (hiện {m['qty']}, Enter = giữ): ")
        if q.isdigit():
            m["qty"] = int(q)
def xem_chuan_bi():
    t = text_chuan_bi()
    print(t)
    if thuc_don and la_co(hoi("Xuất ra file danh_sach_chuan_bi.txt? (c/k): ")):
        # file .txt được tạo cùng thư mục với bep_data.json, mỗi lần xuất sẽ ghi đè bản cũ
        # nội dung: dòng tiêu đề + mỗi nguyên liệu 1 dòng "- tên: số lượng", đã đổi kg/lít và có ghi chú "(đã có trong kho)"
        path = os.path.join(os.path.dirname(FILE_DATA), "danh_sach_chuan_bi.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write("Danh sách cần chuẩn bị\n" + t + "\n")
        print("Đã lưu:", path)
def sua_gia():
    ds = sorted(ING)
    for i, ten in enumerate(ds, 1):
        dv = ING[ten][0]
        k = 1000 if dv in ("g", "ml") else 1  # g, ml quy ra kg, lít cho dễ nhìn
        nhan = {"g": "kg", "ml": "lít"}.get(dv, dv)
        print(f"{i:>2}. {ten:<14}{tien(gia_nl(ten) * k):>10}/{nhan}")
    i = hoi("Nhập số nguyên liệu cần sửa giá (Enter = quay lại): ")
    if i.isdigit() and 1 <= int(i) <= len(ds):
        ten = ds[int(i) - 1]
        k = 1000 if ING[ten][0] in ("g", "ml") else 1
        v = hoi(f"Giá mới của {ten} (đồng/{'kg hoặc lít' if k == 1000 else ING[ten][0]}): ")
        if v.isdigit():
            gia_moi[ten] = int(v) / k   # lưu theo giá mỗi gram / ml
            print("Đã cập nhật giá.")
def khai_thac():
    ms = hoi(f"Min support (Enter = {MIN_SUP}): ")
    mc = hoi(f"Min confidence (Enter = {MIN_CONF}): ")
    try:
        ms = float(ms) if ms else MIN_SUP
        mc = float(mc) if mc else MIN_CONF
    except ValueError:
        ms, mc = MIN_SUP, MIN_CONF
    in_apriori(ms, mc)
def nhap_don():
    for m in MON:
        print(f"{m[0]:>3}. {m[1]}")
    t = hoi("Nhập mã các món khách đã gọi, cách nhau bằng dấu phẩy (Enter = quay lại): ")
    don = sorted(set(doc_so(t, 12)))
    if don:
        don_hang.append(don)
        print(f"Đã ghi nhận đơn: {ten_nhom(don)} (tổng {len(don_hang)} đơn).")

# ===== MENU CHÍNH =====
CHUC_NANG = {
    "1": ("Chọn nguyên liệu trong kho", chon_kho),
    "2": ("Gợi ý món nấu được", chon_goi_y),
    "3": ("Thêm món vào thực đơn", them_mon),
    "4": ("Xem / sửa thực đơn và tổng kết", sua_thuc_don),
    "5": ("Danh sách nguyên liệu cần chuẩn bị", xem_chuan_bi),
    "6": ("Sửa giá nguyên liệu", sua_gia),
    "7": ("Khai thác luật kết hợp (Apriori): combo món hay gọi cùng nhau", khai_thac),
    "8": ("Ghi nhận đơn hàng mới (dữ liệu cho Apriori)", nhap_don),
}
def menu_chinh():
    doc_file()
    while True:
        print("\n=== BẾP VÀ THỰC ĐƠN NHÀ HÀNG ===")
        for k, (ten, _) in CHUC_NANG.items():
            print(f"{k}. {ten}")
        print("0. Thoát")
        c = hoi("Chọn: ")
        if c == "0":
            ghi_file()
            print("Đã lưu. Hẹn gặp lại!")
            return
        if c in CHUC_NANG:
            print()
            CHUC_NANG[c][1]()
            ghi_file()
        else:
            print("Lựa chọn không hợp lệ.")

# ===== CHẠY THỬ =====
def demo():
    kho.update(["thịt bò", "bánh phở", "xương bò", "hành lá", "hành tây", "gừng", "nước mắm",
                "giá đỗ", "rau thơm", "cà phê", "sữa đặc", "đường", "chuối", "nước cốt dừa"])
    print("Kho mẫu:", ", ".join(sorted(kho)))
    print("\n--- Gợi ý món ---")
    in_goi_y()
    for ma, sl in [(1, 40), (6, 25), (8, 20), (10, 15), (11, 40)]:
        thuc_don[ma] = {"price": gia_goi_y(ma), "qty": sl}
    thuc_don[6]["price"] = 20000  # cố ý đặt giá thấp để thấy cảnh báo tỉ lệ vốn
    print("\n--- Thực đơn mẫu ---")
    in_thuc_don()
    print("\n--- Cần chuẩn bị ---")
    print(text_chuan_bi())
    print("\n--- Khai thác luật kết hợp (Apriori) ---")
    in_apriori(MIN_SUP, MIN_CONF)

if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        menu_chinh()
