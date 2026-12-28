# P3.8 · Xuất hoạt ảnh GLB trực tiếp từ Bob X

Dùng bản Bob có hỗ trợ `--animate`. Ví dụ tự chạy từ thư mục gốc, không cần Python hoặc tệp mô hình.

```sh
echo 'ball = sphere(.5,32) | move(0,0,.5+sin(pi*t))' > bounce.pipe
bob eval --animate Bounce --fps 24 --frames 25 --out Bounce.glb bounce.pipe
```

Để xuất [cảnh chớp mắt](blink.pipe) từ Head.obj của [P3.6](PRESSURE.md), chạy lệnh sau. [Script](export_blink.sh) gọi duy nhất một lần Bob để dựng và đóng gói GLB.

```sh
sh bench/atlas/export_blink.sh bob Head.obj Blink.glb
```

## Thời gian và tư thế

- `--animate NAME` dùng toàn cảnh và giữ tên mesh. Bỏ tùy chọn này để giữ cách xuất GLB tĩnh. Lệnh xuất hoạt ảnh yêu cầu ít nhất hai khung, tệp đầu ra GLB và có thay đổi hình học.
- Mặc định lấy mỗi khung từ 0 đến N−1. Thời lượng clip là (N−1)/fps. Cảnh Blink có 157 mốc tiềm năng, gồm mốc trở về tư thế mở tại 2,6 giây. Phát vòng lặp ở 60 fps có 156 khung riêng trong một chu kỳ.
- `--keys 0,2,4=0` với `--frames 5` tính khung 0 và 2, dùng lại toàn bộ tư thế khung 0 ở khung 4. Các mốc phải tăng nghiêm ngặt và có đủ hai đầu. Sau dấu bằng là số khung đã liệt kê trước đó. Bob không chạy lại script để xác nhận tư thế do người dựng chỉ định.
- Trình xem nội suy tuyến tính giữa các mốc. Chọn thêm mốc khi chuyển động cong hoặc nhanh. Danh sách này chỉ điều khiển GLB, các lệnh render vẫn đánh giá Bob-Pipe theo từng khung.
- Mỗi mesh chuyển động lưu một morph target cho mỗi tư thế khác tư thế gốc và không trùng nhau. Mỗi target chứa độ lệch POSITION và NORMAL theo thứ tự góc tam giác. Các mesh có cùng chuỗi trọng số dùng chung sampler. Mesh tĩnh không có target.

## Phạm vi

Chỉ hỗ trợ biến dạng có số đỉnh, thứ tự mặt, cách chia tam giác, góc làm mượt và danh sách part ổn định. Tác giả cần giữ cùng ý nghĩa cho từng đỉnh qua các tư thế. Bob kiểm tra các mốc được tính. Vật liệu, camera và đèn lấy ở khung đầu. Chưa có xương, kênh biến đổi riêng cho vật rắn hay hoạt ảnh vật liệu. Giới hạn 256 target mỗi mesh và tổng cộng 16 triệu góc tam giác cho các target. Khả năng phát nhiều target phụ thuộc trình xem và GPU.

## Đo trên CPU Linux ngày 28/12/2026

Cùng Head.obj và cảnh Blink, 10 lượt mỗi cách sau làm nóng, đảo thứ tự. Đo toàn lệnh gồm khởi động, dựng và ghi tệp. Không bao gồm render ảnh. Bản P3.7 gọi Bob năm lần rồi đóng gói trong Python.

| Cách xuất | Trung vị |
|---|---:|
| P3.7 với Python | 1,429 giây |
| P3.8 tính lại 22 mốc | 2,284 giây |
| P3.8 với 22 mốc dùng lại 5 tư thế | 0,671 giây |

Hai cấu hình P3.8 xuất tệp khớp từng byte. Kết quả 22.783.372 byte, 25 mesh, 8 mesh chuyển động, 4 target mỗi mesh chuyển động. Dữ liệu vị trí và pháp tuyến gốc, 64 mảng độ lệch, thời gian và trọng số khớp P3.7. Three.js đọc và phát đủ 156 khung. glTF Validator báo 0 lỗi, 0 cảnh báo. Đây là số đo cho cảnh lặp tư thế, không phải tốc độ chung cho mọi hoạt ảnh.

## Kiểm thử

Python và Node.js chỉ phục vụ kiểm thử. Xem [P3.7](BLINK.md) để cài các gói kiểm tra Three.js.

```sh
python bench/atlas/check_native_glb.py bob
python bench/atlas/check_blink.py bob Head.obj
python bench/check_glb.py Blink.glb
node bench/atlas/check_blink.mjs Blink.glb
```
