# Bob X P1.4 · Ánh sáng Meridian 04 · 27/12/2026

Bob đã có đèn diện tích, đọc ảnh HDR Radiance, lấy mẫu theo độ sáng và kết hợp với hướng phản xạ do vật liệu sinh ra (MIS). Bản này thêm `world(hdri="studio.hdr",rotation=60,strength=.48,hdri_samples=2)`. Tham số mới nhận số nguyên 1 đến 8, mặc định 1. Nó điều khiển số hướng lấy mẫu trực tiếp từ HDRI ở mỗi điểm chạm đục. Không thay đổi số tia camera hoặc số lần nảy tối đa.

Mỗi hướng thuộc một khoảng xác suất bằng nhau trên phân phối tích lũy của ảnh. Các khoảng dùng cùng độ lệch ngẫu nhiên và tọa độ trong pixel để giữ số chiều ngẫu nhiên cho các lần nảy sau. Trọng số MIS trên cả hai đường đi dùng mật độ nhân với số hướng. Cộng các đóng góp trước khi giới hạn cường độ gián tiếp. Kiểm tra từ chối 0, 9, −1 và 1,5.

## Thí nghiệm

- Meridian 04 với vân P1.3, camera hero, 192 × 192, 4 mẫu camera mỗi pixel, 4 lần nảy, ACES, tắt khử nhiễu. Seed 1 đến 8, đổi thứ tự từng lượt. Trung vị tổng thời gian lệnh kể cả ghi PNG trên Linux x86-64.
- Studio dùng ba đèn diện tích và nền cũ. HDRI dùng bản đồ tổng hợp 512 × 256 với năm hộp sáng do [softbox.py](softbox.py) tạo, không thêm đèn diện tích. Chọn góc 60° sau khi kiểm tra độ rõ bánh răng. Hai cách chiếu sáng khác nhau về phân bố và độ sáng. Chỉ so hiệu quả tăng số hướng giữa các dòng HDRI.
- Dùng một ảnh phân vùng theo tên chi tiết. Vùng tối gồm 4.552 pixel trên mặt số, nền máy, thành và cầu máy. Vùng kim loại gồm 2.593 pixel trên vành, vỏ, vạch giờ, núm và bánh răng. Loại phần lớn pixel biên lẫn màu.
- Đổi RGB của PNG sang độ sáng theo trọng số 0,2126, 0,7152 và 0,0722. Tính phương sai mẫu qua 8 seed tại mỗi pixel, lấy trung bình trong vùng rồi căn bậc hai. Số càng thấp, ảnh càng ít dao động. Số đo gồm cả nhiễu biên hình học và ảnh hưởng của ánh xạ tông màu. Đây không phải sai số so với ảnh tham chiếu hội tụ.

| Ánh sáng | Độ sáng tối / kim loại | Nhiễu vùng tối | Nhiễu kim loại | Giây |
|---|---:|---:|---:|---:|
| Studio | 43,51 / 152,18 | 13,75 | 20,97 | 1,000 |
| HDRI ×1 | 36,94 / 149,38 | 17,86 | 39,77 | 0,932 |
| HDRI ×2 | 37,07 / 150,57 | 16,75 | 37,06 | 1,026 |
| HDRI ×4 | 37,26 / 152,25 | 15,75 | 33,56 | 1,328 |

Với cảnh này, ưu tiên studio để giảm nhiễu. HDRI ×2 giảm 6,3% nhiễu vùng tối và 6,8% trên kim loại so với ×1, mất thêm 10,2% thời gian. Mức ×4 giảm 15,6% nhiễu kim loại, mất thêm 42,5% thời gian. Chưa đối chiếu ở cùng ngân sách thời gian. Ảnh xem cuối dùng HDRI ×2, 1080 × 1080, 14 mẫu camera và bật khử nhiễu.

## Tái lập

Dùng NumPy và Pillow cho công cụ kiểm thử. Chạy từ thư mục gốc với thư mục kết quả chưa tồn tại.

```sh
python tools/atlas/check_lighting.py /path/to/p13 /path/to/p14 /tmp/bob-p14
python tools/atlas/time_lighting.py /path/to/p13 /path/to/p14 /tmp/bob-p14
cd /tmp/bob-p14
/path/to/p14 eval --render watch.png env2.pipe
```

Để tạo riêng bản đồ, chạy `python tools/atlas/softbox.py studio.hdr`. Dùng `python tools/atlas/calibre.py --surface --hdri --hdri-samples 2` để xuất cảnh. Đường dẫn ảnh HDR tính từ thư mục chạy Bob.

## Tương thích và tốc độ mặc định

So bản Linux x86-64 biên dịch Rattle `-O3 --whole-program` ở chế độ unproved với P1.3 (d10ccb5). Kiểm tra RGB ở 192 × 192 và PNG ở 128 × 128. Khi bỏ qua hdri_samples, ảnh studio và HDRI đều khớp bản cũ. Ở 128 × 128, 2 mẫu, bật khử nhiễu, đảo thứ tự từng cặp trong 20 lượt mỗi bản. Trung vị thời gian từ lúc gọi lệnh đến khi ghi xong ảnh studio là 697,58 → 685,27 ms và HDRI là 683,76 → 671,23 ms. Chênh lệch dưới 2% trên máy dùng chung. Chưa đo RAM đỉnh hay so thời gian ở độ phân giải cuối.

32/32 kiểm thử Python, smooth_add và native input đạt. Chưa xác minh CI của nhánh này.
