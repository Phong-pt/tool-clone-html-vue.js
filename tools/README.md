# dh — lưu trang web để xem lại offline

Ghi lại một trang trong lúc bạn xem, rồi cho phép mở lại sau này khi không có
mạng. Một bài = một thư mục = ba file. Không sinh ra gì khác.

Sinh ra để lưu bài học trên các nền tảng dạy học, nhưng dùng được cho nhiều
loại trang khác — xem mục [Clone được những gì](#clone-được-những-gì) để biết
chỗ nào được, chỗ nào không.

---

## Cài đặt

Cần Python 3.10 trở lên.

```bash
git clone https://github.com/Phong-pt/tool-clone-html-vue.js.git
cd tool-clone-html-vue.js

python3 -m venv tools/venv
tools/venv/bin/pip install -r requirements.txt
tools/venv/bin/playwright install chromium
```

Nếu `python3 -m venv` báo thiếu `ensurepip` — **rất hay gặp trên Debian/Ubuntu**:

```bash
sudo apt install python3.12-venv
```

Không có quyền `sudo` thì tự nạp pip vào môi trường ảo:

```bash
python3 -m venv --without-pip tools/venv
curl -sS https://bootstrap.pypa.io/get-pip.py | tools/venv/bin/python
```

Tạo lệnh `dh` gọi được từ mọi nơi:

```bash
tools/venv/bin/python tools/dh.py install
```

Lệnh này tự suy đường dẫn từ vị trí của `dh.py`, nên chạy ở đâu cũng đúng.
Nếu về sau bạn di chuyển thư mục dự án, chạy lại đúng lệnh trên là xong.

Chromium của Playwright nằm ở `~/.cache/ms-playwright/` (khoảng 650 MB), ngoài
thư mục dự án. Lỡ xoá thì cài lại bằng lệnh `playwright install chromium` ở trên.

## Những gì tool sinh ra sẽ không được commit

`.gitignore` đã loại sẵn ba thứ, đừng gỡ ra:

- `browser-profile/` — chứa cookie và phiên đăng nhập của bạn
- `lessons/` và `*.har` — nội dung đã lưu, thuộc bản quyền bên cung cấp
- `tools/venv/` — môi trường Python, cài lại bằng `requirements.txt`

---

## Dùng

```bash
dh save            # mở trình duyệt, bạn xem, đóng cửa sổ → tự lưu
dh save <url>      # mở thẳng địa chỉ đó cho nhanh
dh list            # danh sách bài đã lưu
dh read <số|tên>   # mở bản đọc
dh open <số|tên>   # xem lại y hệt web thật, mũi tên phải để chuyển slide
```

`<số|tên>` là số thứ tự trong `dh list`, hoặc một phần tên thư mục:
`dh read 0` và `dh read access-control` cho cùng kết quả.

### Quy trình lưu một bài

1. Chạy `dh save`. Một cửa sổ Chromium nền xanh đậm hiện ra với chữ "DANG GHI".
2. Gõ địa chỉ vào **thanh địa chỉ của cửa sổ đó**. Lướt trong Chrome thường sẽ
   không được ghi lại — chỉ những gì xảy ra trong cửa sổ này mới được ghi.
3. Xem lướt một lượt. Không cần bấm hết từng slide.
4. **Dừng lại ở đúng trang muốn lưu**, rồi đóng cửa sổ.
5. Chờ 30–60 giây. Terminal có vẻ đứng yên — đó là lúc nó chạy lại trang trong
   nền, đi hết các slide, rút nội dung và nhúng ảnh.

Điểm quan trọng nhất ở bước 4: script lấy **trang HTML cuối cùng bạn đang mở
lúc đóng cửa sổ**. Nếu bạn vào bài rồi bấm quay lại trang mục lục mới đóng, nó
sẽ lưu nhầm trang mục lục.

Một lần `dh save` lưu đúng một bài. Muốn ba bài thì chạy ba lần.

Phiên đăng nhập được giữ trong `browser-profile/`, nên chỉ phải đăng nhập lần
đầu. Cửa sổ sẽ báo "trình duyệt đang bị phần mềm tự động điều khiển" — bỏ qua.

---

## Dùng chung một tài khoản trên nhiều máy

Đừng chép thư mục `browser-profile/` sang máy khác. Chromium mã hoá cookie
bằng khoá lấy từ keyring của đúng máy đó, chép đi nơi khác thì giải mã không
ra. Nó còn là 50 MB file nhị phân thay đổi liên tục, rất không hợp để chia sẻ.

Thay vào đó xuất phiên đăng nhập ra JSON — vài KB, văn bản thuần, chạy được ở
mọi máy:

```bash
# Máy đã đăng nhập
dh session-export session.json

# Máy kia, sau khi đã cài đặt xong
dh session-import session.json
dh save <địa-chỉ-bài-học>      # vào thẳng, không phải đăng nhập
```

File này lưu cả cookie lẫn localStorage. Phần localStorage quan trọng vì nhiều
trang giữ token đăng nhập ở đó chứ không chỉ trong cookie — lệnh export tự mở
qua các origin đã biết (lấy từ `url.txt` của những bài đã lưu) để đọc được
chúng. Nghĩa là **nên lưu ít nhất một bài trước khi export**, nếu không nó
không biết cần mở origin nào.

### Cảnh báo

`session.json` **tương đương mật khẩu tài khoản**. Ai có nó là đăng nhập được,
không cần biết mật khẩu và qua được cả xác thực hai lớp. Gửi riêng, đừng đưa
vào repo — `.gitignore` đã chặn sẵn `session*.json`.

Phiên sẽ hết hạn sau một thời gian tuỳ trang. Khi máy kia bị đá ra thì export
lại từ máy còn đăng nhập.

Ngoài ra, phần lớn nền tảng học trực tuyến cấm dùng chung tài khoản trong điều
khoản sử dụng. Đây là việc bạn tự cân nhắc.

---

## Kết quả

```
lessons/<tên-bài-tự-sinh>/
├── doc.html      bản đọc — một file duy nhất, ảnh nhúng sẵn
├── session.har   bản ghi — để xem lại đúng giao diện gốc
└── url.txt       địa chỉ gốc
```

| | `doc.html` | `session.har` |
|---|---|---|
| Mở bằng | trình duyệt bất kỳ | `dh open` (cần Playwright) |
| Giao diện | đơn giản, do tool tự dựng | y hệt web thật |
| Slide / tương tác | gộp phẳng thành một mạch | chạy được như thật |
| Tìm chữ, in ra, gửi đi | tốt | không |
| Dung lượng | ~1 MB | ~7 MB |

Dùng `doc.html` để đọc và tra cứu. Dùng `dh open` khi cần đúng bố cục gốc.

---

## Clone được những gì

**Không, tool này không clone được mọi trang HTML.** Nó ghi lại *một phiên xem
cụ thể*, không phải tải về cả website.

### Làm tốt

| Loại | Vì sao được |
|---|---|
| Trang render sẵn ở máy chủ (Nuxt, Next, WordPress, HTML tĩnh) | nội dung nằm sẵn trong HTML |
| Trang cần đăng nhập | phiên đăng nhập được giữ trong profile |
| Ảnh lazy-load | bạn cuộn tới đâu, ghi tới đó |
| Bài giảng dạng slide, tab, mục gập | bản ghi cho ứng dụng chạy lại thật |
| Nội dung do JavaScript dựng | ghi lại cả phản hồi API |
| Code có tô màu cú pháp | chụp sau khi trang dựng xong |

### Không làm được

| Loại | Vì sao không |
|---|---|
| Phần bạn **chưa mở** lúc ghi | không có trong bản ghi thì không dựng lại được |
| Ô tìm kiếm, bộ lọc, phân trang chưa bấm | mỗi lần bấm là một request mới, chưa ghi thì hỏng |
| Chat, terminal, thông báo thời gian thực | WebSocket không nằm trong bản ghi |
| Video streaming, video có DRM | tải theo từng đoạn, phát lại không khớp |
| Trang gửi biểu mẫu, thao tác ghi dữ liệu | bản ghi khớp theo địa chỉ, không phân biệt nội dung gửi lên |
| Địa chỉ có mã ngẫu nhiên hoặc mốc thời gian | lần sau sinh ra địa chỉ khác, tra không thấy |
| Ứng dụng kiểm tra hạn đăng nhập trong JavaScript | phát lại sau vài ngày có thể bị đá ra |
| Trang chặn trình duyệt tự động | chặn ngay từ lúc ghi |

### Ranh giới dễ hiểu nhất

Tool này **chụp lại một chuyến đi**, không phải **sao chép một toà nhà**. Những
phòng bạn đã bước vào thì xem lại được đầy đủ; phòng chưa mở cửa thì không có
gì bên trong.

Vì vậy nếu một bài có 10 phần mà bạn chỉ mở 3, bản lưu chỉ có 3 — trừ khi máy
chủ trả sẵn cả 10 phần ngay trong HTML đầu tiên, điều thường gặp ở các trang
bài giảng.

### Riêng `doc.html`

Phần rút nội dung được tinh chỉnh cho **trang dạng bài viết**: tiêu đề, đoạn
văn, danh sách, khối code, ảnh, bảng. Trang dạng bảng điều khiển, biểu đồ, bản
đồ, bảng tính sẽ ra rất ít chữ. Với những trang đó hãy dùng `dh open`.

---

## Khi có trục trặc

**Đóng cửa sổ rồi mà không thấy gì được lưu.** Kiểm tra xem bạn có lướt đúng
trong cửa sổ do `dh save` mở ra không. Lướt trong Chrome thường thì không ghi
được gì.

**Lưu nhầm trang.** Lưu lại, lần này đóng cửa sổ khi đang ở đúng trang cần lưu.
Terminal in ra dòng `Bai: <địa chỉ>` cho biết nó đã chọn trang nào.

**`dh open` hiện trang trần trụi không có định dạng.** Nghĩa là CSS không tới
nơi. Thường do trang cần file mà lúc ghi trình duyệt lấy từ bộ nhớ đệm nên
không đi qua mạng. Lưu lại bài đó một lần nữa.

**`doc.html` thiếu nội dung.** Trang có phần chỉ hiện khi bấm mà lúc ghi bạn
chưa bấm. Lưu lại, nhớ mở hết các mục gập và tab trước khi đóng cửa sổ.

**Chờ quá lâu sau khi đóng cửa sổ.** Bước dựng `doc.html` mất 30–60 giây vì nó
chạy lại toàn bộ trang trong nền. Trên 3 phút thì mới là có vấn đề.

---

## Ba cái bẫy đã mất nhiều công mới tìm ra

Ghi lại để sau này sửa code khỏi vấp lại.

**Một địa chỉ được ghi nhiều lần, và các bản ghi không giống nhau.** Cùng một
file CSS có bản kèm `content-type: text/css`, có bản để trống. Lấy bừa bản đầu
tiên thì hỏng: Chromium từ chối áp dụng stylesheet không khai báo đúng kiểu,
trang hiện ra hoàn toàn không có định dạng. Phải chấm điểm từng bản ghi rồi
chọn bản đầy đủ nhất, đồng thời tự suy kiểu file từ đuôi khi thiếu.

**Ảnh minh hoạ hay bị bọc trong `<button>`** để bấm vào phóng to. Xoá thẻ bọc
khi dọn giao diện là mất luôn ảnh bên trong — phải gỡ vỏ, giữ ruột.

**Playwright bản đồng bộ chỉ xử lý sự kiện khi luồng chính gọi vào nó.** Vòng
lặp chờ phải dùng `page.wait_for_timeout()`; dùng `time.sleep()` thì các sự
kiện không bao giờ được phân phát và không ghi được gì cả, dù trình duyệt vẫn
tải trang bình thường.

Thêm một điều đáng nhớ về hướng tiếp cận: lưu trang tĩnh rồi gỡ JavaScript
**luôn vỡ** với giao diện dạng slide, vì các slide nằm đè lên nhau ở cùng một
toạ độ và chỉ JavaScript mới tách chúng ra. Đó là lý do có `session.har` — cho
ứng dụng chạy lại thật thay vì cố dựng lại bằng CSS.

---

## Dung lượng

| | |
|---|---|
| Mỗi bài | 6–10 MB |
| `tools/venv` | 153 MB (Playwright) |
| `browser-profile` | 53 MB (phiên đăng nhập) |
| Chromium, ngoài thư mục này | ~650 MB |

Bản ghi chỉ giữ đúng những request mà bài đó thật sự dùng khi phát lại, nên
nhỏ hơn nhiều so với ghi tất cả — với bài mẫu là 37 request thay vì 226, tức
8,7 MB thay vì 27,6 MB.

---

## Lưu ý về bản quyền

Bản lưu là để bạn xem lại nội dung mình có quyền truy cập. Nội dung vẫn thuộc
bản quyền của bên cung cấp — đừng phát tán lại.
