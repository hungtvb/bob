# Bob X P3.17 · Chi phí dựng hình và dò tia trên Grove

Ngày 29/12/2026. Linux x86-64, Rattle `--unproved -O3 --whole-program`, 9 luồng. Grove là bài thử tổng hợp gồm 1.024 lá giống nhau xếp thành lưới. Kết quả chưa đại diện cho rừng nhiều loài cây.

## Dùng chung hình học

[Cảnh gốc](grove.pipe) có 270.336 tam giác. [Cảnh dùng chung](grove_shared.pipe) bật `shared=true` trên lệnh `inst`, lưu một mẫu 264 tam giác và 1.024 phép đặt. Tính năng này đã có ở P3.16. P3.17 giữ nguyên đường render mặc định.

Trung vị từng cột của bản P3.16, sau một lượt khởi động mỗi cấu hình. Mỗi cấu hình chạy 12 lần ở 128 × 128, 3 mẫu mỗi pixel và 4 lần ở 1280 × 720, 12 mẫu mỗi pixel.

| Kích thước | Dùng chung | Chuẩn bị hình học và BVH (ms) | Dò tia (ms) | Toàn lệnh (ms) | RSS đỉnh (KiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| 128 × 128 | Tắt | 194,95 | 15,10 | 269,99 | 83 938 |
| 128 × 128 | Bật | 0,40 | 11,40 | 59,75 | 14 848 |
| 1280 × 720 | Tắt | 197,65 | 1 745,60 | 2 441,49 | 226 988 |
| 1280 × 720 | Bật | 0,50 | 1 699,70 | 2 108,83 | 149 228 |

Bật dùng chung giảm thời gian toàn lệnh 77,87% ở preview và 13,63% ở 720p. RSS đỉnh 720p giảm 34,26%. Chuẩn bị hình học và BVH chiếm phần lớn thời gian preview khi tắt dùng chung. Chênh lệch nhỏ giữa các lần đo dò tia preview trước đây chưa đủ để kết luận có hồi quy.

[Dữ liệu 64 lượt](grove_720p.csv) dùng `build=0` cho P3.16 và `build=1` cho [thử nghiệm dừng sớm](any_hit_trial.patch). Thứ tự bốn cấu hình luân phiên để cân bằng vị trí. Ảnh khớp SHA-256 theo độ phân giải. Khi dùng chung, bản thử dừng tia bóng ngay ở tam giác chắn đầu tiên mất 2 177,92 ms tại 720p, tăng 3,28%. Bản thử chỉ lưu dạng patch cho nghiên cứu.

## Chi phí truy vấn

[Bản đo riêng](ray_times.patch) cộng thời gian thực trên từng luồng cho các lời gọi giao điểm trong vòng lặp chính và ba vị trí kiểm tra bóng trực tiếp. [Tám lượt đo](grove_queries.csv) ở 720p đều khớp ảnh chuẩn, mỗi chế độ bốn lượt sau khởi động.

| Nhóm | Số truy vấn mỗi ảnh | Tắt dùng chung (ms) | Bật dùng chung (ms) |
| --- | ---: | ---: | ---: |
| Tia camera | 11 059 200 | 970,53 | 943,52 |
| Tia sau lần nảy đầu | 11 312 662 | 1 217,04 | 1 175,08 |
| Tia bóng | 33 797 191 | 3 223,73 | 3 178,07 |

Với hình học dùng chung, bóng chiếm khoảng 60% tổng ba trung vị. Thời gian cộng dồn giữa các luồng có thể vượt thời gian toàn lệnh và bao gồm chi phí đo đồng hồ. Truy vấn giao điểm gồm cả xử lý bề mặt và mặt đất. Phép đo không bao quát tính vật liệu, lấy mẫu ánh sáng, các truy vấn phụ trong vật liệu hay khử nhiễu.

## Tái hiện

Từ ba bản sao sạch cùng commit, biên dịch cùng cờ như trên. Dùng bản nguyên gốc cho `BASE`, chạy `git apply bench/atlas/any_hit_trial.patch` trước khi biên dịch `TRIAL`, và `git apply bench/atlas/ray_times.patch` trước khi biên dịch `TIMED` ở bản sao thứ ba. Hai patch độc lập. Chọn tên CSV mới.

```sh
python bench/atlas/profile_grove.py "$BASE" "$TRIAL" measurements.csv
python bench/atlas/query_grove.py "$TIMED" queries.csv
"$BASE" eval --size 1280x720 --spp 12 --render grove.png bench/atlas/grove_shared.pipe
```
