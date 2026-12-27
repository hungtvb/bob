# Bob X P1.6 · Lấy mẫu thích ứng · 27/12/2026

Dùng `render(size=(864,864),spp=24,adaptive=.12,bounces=8,denoise=true,tonemap=aces)`. Bỏ `adaptive` hoặc đặt bằng 0 để giữ số mẫu cố định. Dùng số từ 0 đến 1. Số càng cao càng dễ dừng. Đây là ngưỡng thử nghiệm, không đảm bảo phần trăm sai số.

## Cơ chế

- Mỗi bốn mẫu, ước lượng sai số chuẩn độ sáng trên dữ liệu tuyến tính. So với ngưỡng nhân độ sáng trung bình cộng phần bù 0,04. Hai lần liên tiếp phải đạt yêu cầu. Sớm nhất có thể dừng ở mẫu thứ 8.
- Khi phương sai màu vật liệu từ 0,0025 trở lên hoặc bình phương độ dài pháp tuyến trung bình không vượt 0,98, tiếp tục lấy mẫu. Hai điều kiện giúp bảo vệ vùng có cạnh và nhiều vật liệu.
- Màu, màu vật liệu và pháp tuyến chia theo số mẫu thực tế. Với pixel dừng sớm, ước lượng phương sai truyền cho bộ khử nhiễu dùng mẫu số n−1 thay vì lấy giới hạn mẫu chung. Bộ lọc a-trous vẫn dùng hướng dẫn từ màu vật liệu và pháp tuyến.
- Dòng thống kê thêm `mean_spp` khi bật. Mỗi hàng lưu một bộ đếm, không cấp thêm bản đồ số mẫu toàn ảnh.

## Đối chứng

Dùng cùng cảnh Meridian Atelier, Linux x86-64, Rattle `-O3 --whole-program`, chế độ unproved. So với bản P1.5 tại nhánh Atelier (936e672). Render 288 × 288, 8 lần nảy, 24 mẫu tối đa. Đảo thứ tự hai chế độ theo seed 1–6. Thời gian tính từ khi gọi lệnh tới khi ghi xong PNG. Cả hai chế độ bật khử nhiễu. Ảnh tham chiếu dùng 128 mẫu cố định, seed 73, không khử nhiễu.

Sai số tuyệt đối trung bình (MAE) đo trên RGB của PNG, thang 255. Vùng bánh răng trên trái lấy x từ 69 đến 144, y từ 70 đến 129. Vùng vạch phút lấy x từ 37 đến 73, y từ 57 đến 104. Hai vùng có cả nền. Đây là kiểm tra ảnh, không phải phép đếm từng răng.

## Tái lập

Chạy từ gốc repo với NumPy và Pillow. Thư mục đầu ra phải chưa tồn tại.

```sh
python tools/atlas/check_sampling.py /path/to/p15 /path/to/p16 /tmp/meridian-p16
cd /tmp/meridian-p16
/path/to/p16 eval --render preview.png adaptive.pipe
```

## Kết quả Meridian Atelier

| Chế độ | Mẫu trung bình | Giây trung vị | MAE toàn ảnh | Bánh răng | Vạch phút |
|---|---:|---:|---:|---:|---:|
| Cố định | 24 | 4,379 | 7,959 | 9,102 | 10,826 |
| Adaptive 0,12 | 15,997 | 3,473 | 7,874 | 9,008 | 10,420 |

Trung vị giảm 20,7% trong thử nghiệm sáu cặp. Ở ảnh 864 × 864, một lượt dùng trung bình 15,362 mẫu. Chưa đo trung vị ở kích thước này. Số đo tốc độ lấy ở bản thử P1.6 trước khi bổ sung điều khiển cường độ khử nhiễu. Không suy rộng sang cảnh khác. Tiêu chí dừng phụ thuộc mẫu đã quan sát nên có thể gây thiên lệch, nhất là vùng lóe hiếm. Chưa kiểm tra nhấp nháy trong hoạt ảnh, RAM đỉnh hoặc CI.

## Mức khử nhiễu

`denoise_mix` nằm trong đoạn 0 đến 1. Giá trị 0 bỏ qua bộ lọc. Giá trị 1 là mặc định cũ. Khi bật khử nhiễu, giá trị ở giữa trộn ảnh gốc với ảnh lọc trong không gian tuyến tính trước khi xử lý phơi sáng và tông màu. Tham số này độc lập với `adaptive`. Chạy thêm từ gốc repo sau khi lưu bộ ảnh đối chứng.

```sh
python tools/atlas/check_mix.py /path/to/p16 /tmp/meridian-p16
```

| Mức lọc | MAE toàn ảnh | Bánh răng | Vạch phút | RMSE |
|---|---:|---:|---:|---:|
| 0 | 7,047 | 7,175 | 8,685 | 11,415 |
| 0,5 | 6,413 | 6,976 | 8,544 | 11,899 |
| 1 | 7,874 | 9,008 | 10,420 | 16,670 |

Trên sáu seed với adaptive 0,12, mức 0,5 cho MAE thấp nhất ở cả ba vùng nhưng còn hạt ở nền tối. Tắt lọc cho RMSE thấp nhất. Ảnh tham chiếu vẫn có nhiễu và phép đo trên một cảnh chưa đủ để đổi mặc định. Bản cuối với mức 1 giữ nguyên RGB cả sáu ảnh adaptive của bản thử. Mức 0 trùng ảnh tắt lọc ở seed 6. Đã kiểm tra giá trị ngoài miền, kích thước lẻ và mức trần 1, 8, 9, 24.
