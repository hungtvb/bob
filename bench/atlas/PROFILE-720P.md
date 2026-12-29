# Bob X P3.15 · Render CPU 1280 × 720

Ngày 29/12/2026. Linux x86-64, Rattle `--unproved -O3 --whole-program`, 9 luồng. Mỗi cảnh dùng 3 mẫu mỗi pixel khi đo tốc độ. Đây là phép đo ở độ phân giải 720p với ít mẫu. Không dùng các số này để dự báo thời gian cho 64 hoặc 128 mẫu.

## Thay đổi

- Bộ lọc à trous giữ nguyên bốn lượt và thứ tự phép tính. Mỗi luồng trả hàng ảnh riêng. Sau khi tất cả đọc xong, Bob ghi kết quả trở lại bộ đệm đầu vào và phục hồi màu bề mặt tại chỗ. Giải phóng các bộ đệm phụ sau lần đọc cuối.
- Chia chuyển đổi màu RGB thành các đoạn liên tiếp, tối thiểu 32.768 pixel mỗi luồng. Ghép đúng thứ tự ảnh ban đầu. Ảnh dưới 65.536 pixel và cấu hình một luồng dùng đường tuần tự.
- Thêm `post` cho phần sau khử nhiễu gồm giải phóng bộ đệm, bloom và hiệu ứng ống kính, `rgb` cho chuyển đổi màu. Hai bộ đếm này chỉ có từ P3.15. Ghi PNG nằm ngoài `rgb`.

## Đo đối chứng

Sau một lượt chạy khởi động mỗi bản, chạy đủ sáu hoán vị của ba bản để cân bằng thứ tự. [Dữ liệu 36 lượt](profile_720p.csv) dùng chỉ số 0 cho P3.13, 1 cho P3.14 và 2 cho P3.15. Ảnh cùng cảnh phải khớp SHA-256, số tam giác, độ phân giải, số mẫu và số luồng. Mỗi cột là trung vị độc lập. Thời gian toàn lệnh bao gồm đọc cảnh, chuẩn bị, render và ghi PNG.

| Cảnh | Bản | Dò tia (ms) | Khử nhiễu (ms) | Toàn lệnh (ms) | RSS đỉnh (MiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| bicycle | P3.13 | 825,60 | 356,65 | 1551,55 | 171,85 |
| bicycle | P3.14 | 874,05 | 355,95 | 1545,58 | 172,12 |
| bicycle | P3.15 | 856,95 | 303,50 | 1451,58 | 165,75 |
| emissive_lights | P3.13 | 1153,25 | 328,85 | 1750,78 | 153,69 |
| emissive_lights | P3.14 | 1119,45 | 317,80 | 1729,09 | 153,87 |
| emissive_lights | P3.15 | 1109,95 | 343,30 | 1674,22 | 147,86 |

So với P3.14, thời gian toàn lệnh giảm 6,08% trên Bicycle và 3,17% trên Emissive Lights. RSS đỉnh giảm tương ứng 3,70% và 3,91%. Thời gian khử nhiễu giảm 14,74% trên Bicycle nhưng tăng 8,02% trên Emissive Lights trong lần đo này. Bộ đếm dò tia bao gồm tạo và thu thập hàng ảnh. Mã tính đường đi tia vẫn giữ nguyên. Mức chênh nhỏ giữa các bản có thể do tải máy.

## Cách tái hiện

Từ thư mục gốc, dùng ba binary Linux với cùng cấu hình biên dịch. Chọn thư mục đầu ra chưa tồn tại.

```sh
python bench/atlas/profile_720p.py "$P313" "$P314" "$P315" hd
python bench/atlas/check_color.py "$P314" "$P315"
python bench/atlas/core.py "$P314" "$P315" preview --runs 4
```

Kiểm tra thêm ở 1 và 4 luồng, các kích thước sát ngưỡng xử lý song song và số pixel không chia hết cho số luồng. Sáu cấu hình bao gồm tắt khử nhiễu, pha trộn, bloom, hiệu ứng ống kính và bốn chế độ màu. Tất cả ảnh khớp từng byte với P3.14.

## Đo lại và kiểm tra ảnh

Đo riêng Emissive Lights với P3.14 và P3.15, bỏ một lượt khởi động mỗi bản rồi đảo thứ tự chạy trong [8 cặp tiếp theo](emissive_repeat.csv). Trung vị toàn lệnh giảm từ 1.640,84 xuống 1.583,30 ms (3,51%). Khử nhiễu giảm từ 322,80 xuống 311,95 ms. Hai lượt đo thống nhất về chiều thay đổi của toàn lệnh. Chưa đủ dữ liệu kết luận về tốc độ riêng của bộ lọc trên cảnh này.

Ở 12 mẫu mỗi pixel, cả hai ảnh 720p khớp từng byte với P3.14. Mỗi bản chỉ chạy một lượt mỗi cảnh ở mức này để kiểm tra ảnh. Bộ kiểm tra 128 px cũng khớp 16/16 cặp PNG trên bốn cảnh. Với bốn lượt mỗi bản, thời gian toàn lệnh ở 128 px tăng khoảng 2% trên Atelier và 6,8% trên Emissive Lights, giảm trên Grove và Bicycle. Không ngoại suy mức cải thiện ở 720p cho mọi độ phân giải.
