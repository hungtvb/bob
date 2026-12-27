# P2.2c · Trì hoãn nhân bản hình học trong CLI

Dùng cú pháp [P2.2b](BATCHES.md) với `inst(..., shared=true)`. Mặc định không bật chia sẻ. Trình gọi trực tiếp Interp vẫn nhận danh sách mesh đầy đủ.

CLI lưu tên, chỉ số mẫu và ma trận biến đổi thay cho từng mesh đầy đủ. Khi tính hộp bao, renderer biến đổi từng đỉnh mẫu theo đúng thứ tự phép tính cũ. Trường hợp chỉ tịnh tiến vẫn tận dụng hộp bao mẫu. Lệnh xuất part cuối chỉ tạo mesh cuối. Báo cáo thống kê tạo từng mesh tạm. Các part thông thường được mượn khi xuất để tránh sao chép thêm.

Sửa, xóa, trùng tên, lọc part, vượt giới hạn mẫu làm mịn, bo cạnh hay trộn với part thường có thể buộc Bob bung cả nhóm. Xuất toàn cảnh vẫn tạo toàn bộ hình học. Với tối đa tám part, CLI có thể cần dựng lại mesh để kiểm tra khoảng hở. Tùy chọn `--quiet` bỏ qua báo cáo. Không có bộ nhớ đệm liên khung.

## Phép đo

Linux x86-64, Rattle `-O3 --whole-program --unproved`, 9 luồng render. So bản [P2.2b](https://github.com/hungtvb/bob/commit/d6739b0a51c06920be488014fb1d2714b18288ff) với P2.2c, **cùng bật chia sẻ**. Sáu kiểu lá với vị trí, góc và tỉ lệ riêng. Một cặp làm nóng, 20 cặp đảo thứ tự. [Số liệu từng lượt](lazy.json).

Chương trình [rss.c](rss.c) tạo tiến trình Bob bằng fork và execv, đo RSS đỉnh bằng wait4. Cách này tránh lấy nhầm mức RAM tối thiểu do tiến trình cha Python trước exec. Đồng hồ bao gồm chi phí chương trình đo. Không ghép kết quả RAM với phép đo cũ dùng Python trực tiếp. RSS là đỉnh toàn tiến trình của từng lệnh, không cộng các hàng với nhau.

| Lá | Chế độ | Toàn lệnh (ms) | Đỉnh (MiB) | Giảm RAM |
|---:|---|---:|---:|---:|
| 1056 | eval | 8.32 → 3.09 | 14.57 → 2.29 | 84.32% |
| 1056 | preview | 34.62 → 30.60 | 21.45 → 5.75 | 73.19% |
| 1056 | report | 68.50 → 61.50 | 21.54 → 6.00 | 72.16% |
| 4128 | eval | 40.94 → 6.04 | 46.38 → 3.41 | 92.65% |
| 4128 | preview | 68.11 → 29.57 | 51.70 → 7.74 | 85.03% |

`eval` chỉ đọc và tính cảnh ở chế độ yên lặng. `preview` thêm render PNG 128 × 128, 3 mẫu. `report` render cùng ảnh và in thống kê từng part. Không suy rộng tốc độ sang ảnh sản xuất hoặc cảnh khác.

## Tái lập

Chạy từ gốc repo với hai binary, compiler C và các thư mục đầu ra mới.

```sh
python bench/atlas/lazy.py /path/to/p22b /path/to/p22c /tmp/lazy
python bench/atlas/check_lazy.py /path/to/p22b /path/to/p22c
python bench/atlas/check_shared.py /path/to/p22b /path/to/p22c
python bench/atlas/check_batches.py /path/to/p22b /path/to/p22c
python bench/atlas/core.py /path/to/p22b /path/to/p22c /tmp/control --runs 20
python bench/atlas/batches.py /path/to/p22b /path/to/p22c /tmp/motion --motion
```

Bài kiểm tra xuất so GLB, STL, OBJ, thứ tự tên, cảnh báo, vật liệu và JSON đầy đủ trừ hai trường thời gian. Bảy tình huống chạy hai chế độ xuất part cuối và toàn cảnh. Cả 14 trường hợp khớp. Bài camera so với P2.2b dựng đầy đủ, gồm 96 lá ở 72 × 72, hai mẫu.

## Kết quả hồi quy

- 60 cặp PNG từ ba cấu hình render trên khớp từng byte. Thêm 120 khung camera và 3 khung trong một lệnh `--frames 3` với lá xoay theo frame đều khớp.
- 80 cặp ảnh đối chứng khớp. Trung vị thời gian toàn lệnh trên Atelier giảm 0,65%, Grove giảm 0,50%, Bicycle tăng 1,84%, Emissive Lights giảm 0,57%. Mức tăng lớn nhất dưới ngưỡng 5%.
- 35 kiểm thử Python, 10 ca check_shared, 4 ca check_batches, check_smooth_add và test_native_input đạt.
- Kiểm tra bổ sung một lượt trên Grove 19.008 lá tịnh tiến, 128 × 128, 3 mẫu, chia sẻ bật ở cả hai bản. PNG khớp, RSS đỉnh 205.408 → 16.184 KiB. Đây là một lần kiểm tra riêng, chưa đo trung vị.
- Chưa kiểm tra CI, GPU hay tốc độ sản xuất ở độ phân giải cao.
