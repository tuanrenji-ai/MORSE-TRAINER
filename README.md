# MORSE TRAINER V1 – Portable Windows

Bộ khung dự án V1 để đưa lên GitHub và build ứng dụng Windows Portable bằng GitHub Actions.

## Build
1. Tạo repository GitHub mới, ví dụ `morse-trainer`.
2. Giải nén gói này và upload toàn bộ nội dung lên repository (giữ thư mục `.github`).
3. Mở tab **Actions**, chạy workflow **Build MORSE TRAINER Portable**.
4. Tải artifact `MORSE-TRAINER-PORTABLE` sau khi workflow hoàn tất.
5. Giải nén và chạy `MORSE TRAINER.exe`.

## Chạy thử từ mã nguồn
```bash
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## V1 hiện có
- Giao diện desktop phong cách quân đội.
- Các màn hình: Tổng quan, Học Morse, Huấn luyện, Thu bản điện, Kiểm tra, Học viên, Thống kê, Cài đặt.
- Bốn chế độ thu: Số tắt (đang chờ quy ước), Số dài (Morse quốc tế), Thu chữ, Thu tạp (chữ + số).
- Tốc độ hiển thị theo C/P.
- Phát tín hiệu Morse, nhập đáp án và chấm theo ký tự.
- Lưu dữ liệu cục bộ SQLite.
- Xuất WAV; xuất MP3 qua `lameenc`.
- Build dạng thư mục portable, không cần cài đặt.

## Lưu ý
Đây là bản nền V1 để bắt đầu kiểm thử. Quy ước **Số tắt** chưa được triển khai vì người dùng sẽ cung cấp sau. Quy tắc cấu trúc cụ thể của số tắt/số dài và tiêu chí bài thi chuyên ngành cần được xác nhận trước khi coi là bản phát hành huấn luyện chính thức.
