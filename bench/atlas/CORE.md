# Bob X P2.0 · Chi phí dựng BVH · 27/12/2026

Bản đối chứng dựa trên P1.6 (165357e) và thêm đồng hồ đo riêng trước khi dựng cây. Cả hai bản biên dịch bằng Rattle trên Linux x86-64 với `-O3 --whole-program`, chế độ unproved. Bob dùng 9 luồng. Máy chạy không có thiết bị GPU khả dụng, chưa đo tăng tốc GPU.

## Thay đổi

1. Khi tách một nút BVH, hoán đổi hộp bao và chỉ số cùng lúc. Các vòng quét tiếp theo đọc hộp bao liên tiếp, không cần tra chỉ số rồi nhảy tới một vị trí khác.
2. Khi sắp thứ tự tam giác cuối cùng, đi theo từng chu trình của hoán vị. Di chuyển thuộc tính tô bóng cùng tam giác. Bỏ mảng nghịch đảo dài bằng số tam giác. Không suy ra mức giảm RAM đỉnh từ kích thước của mảng đã bỏ.
3. Giữ trường `bvh` gồm toàn bộ thời gian chuẩn bị hình học và dựng cây. Hai trường mới `geom` và `tree` tách hai khoản này. Khi dùng P1.6 chưa gắn đồng hồ, chỉ có thể so `bvh` tổng. Bộ đọc số liệu phân biệt `spp` và `mean_spp`.

## Cách đo

Dùng NumPy và Pillow để tạo cảnh Atelier. Dùng thư mục đầu ra chưa tồn tại. Để tái lập thời gian riêng của cây trên bản cũ, lấy mã P1.6 rồi thêm hai dòng đo `t_geom` và xuất trường `tree` như trong P2.0.

```sh
python bench/atlas/core.py /path/to/base /path/to/candidate /tmp/atlas-core --runs 20 --size 128 --spp 3
```

Mỗi cảnh có một cặp làm nóng và 20 cặp đo luân phiên thứ tự. Mỗi lượt khởi chạy một tiến trình mới. Tất cả dùng 128 × 128, 3 mẫu mỗi pixel để tập trung đo khâu chuẩn bị cảnh. Ở mức này lấy mẫu thích ứng chưa dừng sớm. So mã băm PNG sau khi dừng đồng hồ. Dừng phép đo nếu hai ảnh trong một cặp khác nhau.

Thời gian thực gồm nạp cảnh và ghi ảnh. CPU là tổng thời gian người dùng và hệ thống của mọi luồng Bob. RAM đo bằng RSS đỉnh của tiến trình Bob qua wait4. Cả ba đều không tính tiến trình Python điều phối. Các số là trung vị riêng từng cột nên không cộng trực tiếp. Kết quả trên máy dùng chung có thể dao động.

## Kết quả P1.6 → P2.0

| Cảnh | Tam giác | Dựng cây (ms) | Toàn lệnh (ms) | CPU (ms) | RSS (MiB) |
|---|---:|---:|---:|---:|---:|
| Meridian Atelier | 190.324 | 176,25 → 161,35 | 1.037,27 → 1.034,00 | 1.803 → 1.809 | 80,9 → 79,4 |
| Grove | 270.336 | 207,10 → 188,55 | 304,93 → 284,74 | 381 → 356 | 84,3 → 82,1 |
| Bicycle | 25.356 | 19,55 → 18,10 | 276,50 → 279,73 | 412 → 421 | 23,7 → 23,6 |
| Emissive lights | 6.636 | 3,90 → 3,70 | 79,75 → 80,25 | 249 → 258 | 14,8 → 14,8 |

80/80 cặp PNG giống nhau. Trung vị dựng cây giảm trên cả bốn cảnh. Thời gian toàn lệnh giảm 6,6% ở Grove, giảm 0,3% ở Meridian, tăng 1,2% ở Bicycle và tăng 0,6% ở Emissive lights. Kết quả nhỏ ở ba cảnh sau chưa cho thấy thay đổi tốc độ đáng kể. Không cảnh nào vượt ngưỡng tăng 5% đề xuất. CPU tăng nhẹ trên ba cảnh. Chưa xác minh CI.

Ảnh Meridian 864 × 864, giới hạn 24 mẫu với adaptive 0,12, khớp từng byte với PNG đã xuất ở P1.6. Một lượt P2.0 ghi nhận 157,5 ms dựng cây và 19.368,8 ms truy vết. Đây là lý do ưu tiên tối ưu truy vết cho ảnh lớn. Kiểm tra phụ trên Meridian 128 × 128 ở P2.0, sáu cặp lệnh thường và `--quiet`, cho trung vị lần lượt 1.011 và 1.036 ms. Chưa thấy lợi ích tốc độ từ tắt báo cáo. 32/32 kiểm thử Python, smooth_add và native input đạt.
