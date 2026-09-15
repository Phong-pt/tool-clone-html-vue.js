# dh — lưu trang web để xem lại offline

Ghi lại một trang trong lúc bạn xem, rồi mở lại sau này khi không có mạng.
Mỗi bài lưu thành một thư mục gồm ba file, không sinh ra gì khác.

Sinh ra để lưu bài học trên các nền tảng dạy học, nhưng dùng được cho nhiều
loại trang khác — xem mục [Clone được những gì](#clone-được-những-gì) để biết
chỗ nào được, chỗ nào không.

---

## Mục lục

- [Yêu cầu](#yêu-cầu)
- [Cài đặt](#cài-đặt)
- [Đăng nhập lần đầu](#đăng-nhập-lần-đầu)
- [Các lệnh](#các-lệnh)
- [Lưu một bài](#lưu-một-bài)
- [Kết quả nhận được](#kết-quả-nhận-được)
- [Clone được những gì](#clone-được-những-gì)
- [Dùng chung tài khoản trên nhiều máy](#dùng-chung-tài-khoản-trên-nhiều-máy)
- [Sao lưu — đọc trước khi dọn dẹp](#sao-lưu--đọc-trước-khi-dọn-dẹp)
- [Khi có trục trặc](#khi-có-trục-trặc)
- [Ghi chú cho người sửa code](#ghi-chú-cho-người-sửa-code)

---

## Yêu cầu

- Linux hoặc macOS (trên Windows thì dùng WSL)
- Python 3.10 trở lên
- Khoảng 1 GB đĩa trống: Chromium ~650 MB, thư viện ~200 MB, mỗi bài 6–10 MB
- Môi trường đồ hoạ — tool mở cửa sổ trình duyệt thật, không chạy được trên
  máy chủ chỉ có dòng lệnh

---

## Cài đặt

### 1. Tải mã nguồn

```bash
git clone https://github.com/Phong-pt/tool-clone-html-vue.js.git
cd tool-clone-html-vue.js
```

Repo để riêng tư, nên bạn phải được chủ repo thêm vào **Settings → Collaborators**
thì mới clone được.

### 2. Tạo môi trường Python

```bash
python3 -m venv tools/venv
```

**Bước này rất hay hỏng trên Debian/Ubuntu**, báo thiếu `ensurepip`. Có quyền
quản trị thì:

```bash
sudo apt install python3.12-venv     # đổi số cho khớp phiên bản Python của bạn
python3 -m venv tools/venv
```

Không có quyền quản trị thì tự nạp pip vào:

```bash
python3 -m venv --without-pip tools/venv
curl -sS https://bootstrap.pypa.io/get-pip.py | tools/venv/bin/python
```

### 3. Cài thư viện và trình duyệt

```bash
tools/venv/bin/pip install -r requirements.txt
tools/venv/bin/playwright install chromium
```

Bước cuối tải khoảng 650 MB, mất vài phút. Chromium được đặt ở
`~/.cache/ms-playwright/`, **nằm ngoài thư mục dự án** — đừng xoá. Lỡ xoá thì
chạy lại đúng lệnh đó.

Trên Linux tối giản có thể thiếu thư viện hệ thống cho Chromium:

```bash
sudo tools/venv/bin/playwright install-deps chromium
```

### 4. Tạo lệnh `dh`

```bash
tools/venv/bin/python tools/dh.py install
```

Lệnh này tự suy đường dẫn từ vị trí của `dh.py`, nên **chạy ở thư mục nào cũng
đúng**. Nó in ra hai đường dẫn để bạn kiểm tra ngay:

```
Da tao: /home/ban/.local/bin/dh
  python : /duong/dan/tool-clone-html-vue.js/tools/venv/bin/python
  du lieu: /duong/dan/tool-clone-html-vue.js/lessons
```

Sau này nếu di chuyển thư mục dự án đi chỗ khác, chạy lại đúng lệnh trên là xong.

Kiểm tra: gõ `dh`, phải hiện ra danh sách lệnh. Nếu báo `command not found`:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc
```

---

## Đăng nhập lần đầu

Nếu trang cần đăng nhập, chạy `dh save` rồi đăng nhập ngay trong cửa sổ hiện
ra. Chỉ phải làm một lần — phiên được giữ trong `browser-profile/`.

Muốn dùng tài khoản của máy khác thì xem
[Dùng chung tài khoản](#dùng-chung-tài-khoản-trên-nhiều-máy).

---

## Các lệnh

| Lệnh | Việc |
|---|---|
| `dh save [url]` | Mở trình duyệt, bạn xem, đóng cửa sổ → tự lưu thành một bài |
| `dh list` | Liệt kê các bài đã lưu, kèm số thứ tự |
| `dh read <số\|tên>` | Mở bản đọc |
| `dh open <số\|tên>` | Xem lại đúng giao diện gốc, mũi tên phải để chuyển slide |
| `dh session-export <file>` | Xuất phiên đăng nhập ra JSON để mang sang máy khác |
| `dh session-import <file>` | Nạp phiên đăng nhập từ JSON vào máy này |
| `dh install` | Tạo lại lệnh `dh` trỏ đúng về bản cài hiện tại |

`<số|tên>` lấy từ `dh list`, hoặc một phần tên thư mục: `dh read 0` và
`dh read access-control` cho cùng kết quả.

---

## Lưu một bài

```bash
dh save
```

Một cửa sổ Chromium nền xanh đậm hiện ra với chữ "DANG GHI".

1. **Gõ địa chỉ vào thanh địa chỉ của cửa sổ đó.** Lướt trong Chrome thường sẽ
   không được ghi — chỉ những gì xảy ra trong cửa sổ này mới tính.
2. **Xem lướt một lượt.** Không cần bấm hết từng slide: máy chủ thường trả sẵn
   toàn bộ nội dung ngay trong HTML đầu tiên, và bước dựng bản đọc tự đi hết
   chúng giúp bạn. Nhưng phần nào chỉ hiện khi bấm (tab ẩn, mục gập) thì phải
   bấm mở ra.
3. **Dừng lại ở đúng trang muốn lưu**, rồi đóng cửa sổ. Tool lấy **trang HTML
   cuối cùng bạn đang mở**. Vào bài rồi bấm quay lại mục lục mới đóng thì nó
   lưu nhầm trang mục lục.
4. **Chờ 30–60 giây.** Terminal có vẻ đứng yên — đó là lúc nó chạy lại trang
   trong nền, đi hết các slide, rút nội dung và nhúng ảnh.

Nhanh hơn thì mở thẳng địa chỉ:

```bash
dh save https://vi-du.com/bai-hoc/1
```

Một lần `dh save` lưu đúng một bài. Muốn ba bài thì chạy ba lần.

---

## Kết quả nhận được

```
lessons/<tên-bài-tự-sinh>/
├── doc.html      bản đọc — một file duy nhất, ảnh nhúng sẵn
├── session.har   bản ghi — để xem lại đúng giao diện gốc
└── url.txt       địa chỉ gốc
```

| | `doc.html` | `session.har` |
|---|---|---|
| Mở bằng | trình duyệt bất kỳ | `dh open` |
| Giao diện | đơn giản, do tool dựng lại | y hệt web thật |
| Slide, tương tác | gộp phẳng thành một mạch | chạy được như thật |
| Tìm chữ, in, gửi đi | tốt | không |
| Dung lượng | ~1 MB | ~7 MB |

`doc.html` mang đi đâu cũng đọc được, không cần cài gì. `dh open` cần đủ bộ
cài đặt vì nó chạy lại ứng dụng thật.

---

## Clone được những gì

**Tool này không clone được mọi trang web.** Nó ghi lại *một phiên xem cụ thể*,
không phải tải về cả website.

### Làm tốt

| Loại | Vì sao được |
|---|---|
| Trang render sẵn ở máy chủ (Nuxt, Next, WordPress, HTML tĩnh) | nội dung nằm sẵn trong HTML |
| Trang cần đăng nhập | phiên đăng nhập được giữ lại |
| Ảnh lazy-load | bạn cuộn tới đâu, ghi tới đó |
| Bài giảng dạng slide, tab, mục gập | bản ghi cho ứng dụng chạy lại thật |
| Nội dung do JavaScript dựng | phản hồi API cũng được ghi |
| Code có tô màu cú pháp | chụp sau khi trang dựng xong |

Ngôn ngữ lập trình của trang **không liên quan**. PHP, Django, Rails, Spring,
Go, React, Vue, Angular — đến lúc tool ghi thì tất cả đã thành HTML, CSS, JS,
ảnh và JSON đi qua HTTP. Tool không bao giờ nhìn thấy máy chủ.

### Không làm được

| Loại | Vì sao không |
|---|---|
| Phần bạn **chưa mở** lúc ghi | không có trong bản ghi thì không dựng lại được |
| Ô tìm kiếm, bộ lọc, phân trang chưa bấm | mỗi lần bấm là một request mới |
| Chat, terminal, thông báo thời gian thực | WebSocket không nằm trong bản ghi |
| Video streaming, video có DRM | tải theo từng đoạn, phát lại không khớp |
| Trang gửi biểu mẫu, thao tác ghi dữ liệu | bản ghi khớp theo địa chỉ, không phân biệt nội dung gửi lên |
| Địa chỉ có mã ngẫu nhiên hoặc mốc thời gian | lần sau sinh ra địa chỉ khác, tra không thấy |
| Trang chặn trình duyệt tự động | chặn ngay từ lúc ghi |

### Cách hiểu đơn giản nhất

Tool **chụp lại một chuyến đi**, không **sao chép một toà nhà**. Phòng nào bạn
đã bước vào thì xem lại được đầy đủ; phòng chưa mở cửa thì bên trong trống rỗng.

### Riêng `doc.html`

Bộ rút nội dung được tinh chỉnh cho **trang dạng bài viết**: tiêu đề, đoạn văn,
danh sách, khối code, ảnh, bảng. Trang dạng quiz, bảng điều khiển, biểu đồ hay
bản đồ sẽ ra rất ít chữ hoặc không có gì — lúc đó tool sẽ báo:

```
Luu y: trang nay khong phai dang bai viet (quiz, bang dieu khien...)
       nen ban doc gan nhu trong. Dung `dh open` de xem dung giao dien.
```

Không phải lỗi. Với những trang đó hãy dùng `dh open`.

---

## Dùng chung tài khoản trên nhiều máy

**Đừng chép thư mục `browser-profile/` sang máy khác.** Chromium mã hoá cookie
bằng khoá lấy từ keyring của đúng máy đó, chép đi nơi khác thì giải mã không
ra. Nó còn là 50 MB file nhị phân thay đổi liên tục.

Thay vào đó xuất phiên ra JSON — vài KB, văn bản thuần, chạy được ở mọi máy:

```bash
# Máy đã đăng nhập
dh session-export session.json

# Máy kia, sau khi cài đặt xong
dh session-import session.json
dh save https://vi-du.com/bai-hoc/2      # vào thẳng, không phải đăng nhập
```

File này giữ cả cookie lẫn localStorage. Phần localStorage quan trọng vì nhiều
trang để token đăng nhập ở đó chứ không chỉ trong cookie — lệnh export tự mở
qua các origin đã biết (lấy từ `url.txt` của những bài đã lưu) để đọc chúng.
Nghĩa là **nên lưu ít nhất một bài trước khi export**, nếu không nó không biết
cần mở origin nào.

### Cảnh báo

`session.json` **tương đương mật khẩu tài khoản**. Ai có nó là đăng nhập được,
không cần mật khẩu và qua được cả xác thực hai lớp. Gửi riêng, đừng đưa vào
repo — `.gitignore` đã chặn sẵn `session*.json`.

Phiên sẽ hết hạn tuỳ trang quy định. Khi máy kia bị đá ra thì export lại từ
máy còn đăng nhập.

Ngoài ra, phần lớn nền tảng học trực tuyến cấm dùng chung tài khoản trong điều
khoản sử dụng, và có thể khoá tài khoản nếu phát hiện đăng nhập nhiều nơi. Đây
là việc bạn tự cân nhắc.

---

## Sao lưu — đọc trước khi dọn dẹp

`.gitignore` **cố ý loại** bốn thứ ra khỏi git:

| Thư mục | Vì sao không đưa lên git |
|---|---|
| `browser-profile/` | chứa cookie và phiên đăng nhập của bạn |
| `lessons/`, `*.har` | nội dung đã lưu, thuộc bản quyền bên cung cấp |
| `session*.json` | tương đương mật khẩu |
| `tools/venv/` | môi trường Python, cài lại bằng `requirements.txt` |

Hệ quả cần nhớ: **`git clone` không mang theo bài đã lưu, và `git` không sao
lưu chúng giúp bạn.** Nếu xoá nhầm `lessons/` thì không có cách nào lấy lại từ
GitHub. Muốn giữ thì tự copy thư mục `lessons/` sang ổ khác.

Trước khi dọn dẹp hay di chuyển thư mục dự án, kiểm tra `dh list` vẫn ra đủ
bài. Nếu vừa lỡ xoá, hãy xem Thùng rác trước khi đổ.

---

## Khi có trục trặc

**`dh: not found` hoặc báo không tìm thấy python.**
Lệnh `dh` chỉ là file hai dòng ghi cứng đường dẫn tới Python và `dh.py`. Nó
không tự cập nhật, nên sẽ sai nếu bạn di chuyển hoặc cài lại thư mục dự án.
Sửa bằng cách chạy lại trong thư mục dự án:

```bash
tools/venv/bin/python tools/dh.py install
```

Đừng tự viết file đó bằng `$PWD` — đứng nhầm thư mục sẽ sinh ra đường dẫn kiểu
`tools/tools/venv/...`.

**`command not found: dh`.**
`~/.local/bin` chưa nằm trong PATH, xem lại bước 4 phần cài đặt.

**Đóng cửa sổ rồi mà không lưu được gì.**
Kiểm tra bạn có lướt đúng trong cửa sổ do `dh save` mở ra không. Lướt trong
Chrome thường thì không ghi được gì.

**Lưu nhầm trang.**
Lưu lại, lần này đóng cửa sổ khi đang ở đúng trang cần lưu. Terminal in dòng
`Bai: <địa chỉ>` cho biết nó đã chọn trang nào.

**`dh open` hiện trang trần trụi không có định dạng.**
CSS không tới nơi, thường vì lúc ghi trình duyệt lấy chúng từ bộ nhớ đệm nên
không đi qua mạng. Lưu lại bài đó một lần nữa.

**`doc.html` gần như trống.**
Trang thuộc dạng ứng dụng chứ không phải bài viết, hoặc có phần chỉ hiện khi
bấm mà lúc ghi bạn chưa bấm. Dùng `dh open`, hoặc lưu lại và mở hết các mục
gập trước khi đóng cửa sổ.

**Chờ rất lâu sau khi đóng cửa sổ.**
Bước dựng `doc.html` mất 30–60 giây vì nó chạy lại toàn bộ trang trong nền.
Quá 3 phút mới là bất thường.

---

## Ghi chú cho người sửa code

Bốn điều đã mất nhiều công mới tìm ra, ghi lại để khỏi vấp lại.

**Một địa chỉ được ghi nhiều lần, và các bản ghi không giống nhau.** Cùng một
file CSS có bản kèm `content-type: text/css`, có bản để trống. Lấy bừa bản đầu
tiên thì hỏng: Chromium từ chối áp dụng stylesheet không khai báo đúng kiểu,
trang hiện ra hoàn toàn không có định dạng. Phải chấm điểm từng bản ghi rồi
chọn bản đầy đủ nhất, đồng thời suy kiểu file từ đuôi khi thiếu.

**Ảnh minh hoạ hay bị bọc trong `<button>`** để bấm phóng to. Xoá thẻ bọc khi
dọn giao diện là mất luôn ảnh bên trong — phải gỡ vỏ, giữ ruột.

**Playwright bản đồng bộ chỉ xử lý sự kiện khi luồng chính gọi vào nó.** Vòng
lặp chờ phải dùng `page.wait_for_timeout()`; dùng `time.sleep()` thì sự kiện
không bao giờ được phân phát và không ghi được gì, dù trình duyệt vẫn tải
trang bình thường.

**Khối chỉ chứa ảnh mà không có chữ** đều sinh ra cùng một khoá khi lọc trùng
lặp, nên bị loại oan. Khối có ảnh phải được miễn lọc trùng.

Còn một điều về hướng tiếp cận: lưu trang tĩnh rồi gỡ JavaScript **luôn vỡ**
với giao diện dạng slide, vì các slide nằm đè lên nhau ở cùng một toạ độ và
chỉ JavaScript mới tách chúng ra. Đó là lý do có `session.har` — cho ứng dụng
chạy lại thật thay vì cố dựng lại bằng CSS.

---

## Bản quyền

Bản lưu là để bạn xem lại nội dung mình có quyền truy cập. Nội dung vẫn thuộc
bản quyền của bên cung cấp — đừng phát tán lại.
