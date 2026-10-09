Cách clone

B1: Cài những thứ cần thiết. Sau khi tạo file dh.py trong thư mục tools thì tôi đã có sẵn dh.bat để chạy file python đó. Có thể đưa dh.bat vào edit eviroment (tự tra mạng) để có thể dùng dh bất cứ đâu hoặc trực tiếp dh.bat luôn (tùy).

B2: Mở trang cần clone. Ví dụ: 
![alt text](image.png)

Nhấn `Ctrl + U` để xem html của trang. Copy toàn bộ đưa cho AI. Bảo AI lọc ra những tên miền có dạng https://learn.dreamhack.io/ và https://learn.dreamhack.io/quiz/ (lưu ý không bảo nó lấy tên miền có chữ wargame và lab, clone vô dụng). Cẩn thận mấy con như gemini hay ngu.

B3: Mở file urls.txt. Điền các URLs ở bước 2. Lưu ý ko comment cùng dòng với tên miền, comment riêng ở 1 dòng được, tốt nhất không comment. Điền thêm URL của chính trang ở bước 2 ta làm để làm syllabus cho dễ học.

B4: Chạy urls.bat trên terminal (khuyên dùng powershell). Code đã được thiết kế tự động chạy tắt và lưu mà không cần click chuột. Xong thì test thử lại với dh open [đường dẫn tương đối và tuyệt đối]. Nên dùng powershell vì nhấn 1 chữ ấn tab nó tự điền đường dẫn dễ dàng hơn. Nhớ là không được để dấu `\` ở cuối. Ví dụ trực quan:

![alt text](image-1.png)

B5: Sau khi clone xong 1 khóa tạo thư mục riêng ứng với tên khóa học ở thư mục course rồi file chuyển sang đó. Để lại thư mục lessons trống (file index.html để đó đừng chuyển sang) để trông sạch sẽ cho lần clone khóa tiếp.
