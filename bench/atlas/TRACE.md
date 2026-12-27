# Bob X P2.1 · Truy vết dưới ánh sáng HDRI

So với [P2.0](CORE.md), Bob hoãn đổi hướng tia thành tọa độ trên ảnh môi trường cho đến khi mẫu đóng góp được ánh sáng. Khi tia chạm nền, phép tính độ sáng và mật độ xác suất dùng chung tọa độ. Với mẫu chiếu sáng trực tiếp, Bob kiểm tra hướng, phản ứng bề mặt và bóng che trước khi tính mật độ. Thứ tự lấy số ngẫu nhiên, phép nội suy, độ chính xác và cách chiếu lại hướng ở biên pixel được giữ nguyên.

Đã bỏ hai hướng thử nghiệm sau khi chạy sàng lọc ngắn. Đổi thứ tự kiểm tra các nút con BVH và tính đồng thời các điều kiện giao hộp, tam giác đều cho kết quả thiếu ổn định. Bản thử riêng cho hộp bị gián đoạn khi biên dịch lại, không đưa vào số liệu. Bản so sánh cuối chỉ sửa đường ánh sáng môi trường.

## Cách đo

Linux x86-64, Rattle `-O3 --whole-program --unproved`, Bob chạy 9 luồng. Đối chứng từ `0e4c463`. Cài NumPy và Pillow, chạy từ gốc repo với hai thư mục đầu ra mới.

```sh
python bench/atlas/core.py /path/to/p20 /path/to/p21 /tmp/standard --runs 20 --size 192 --spp 3
python bench/atlas/core.py /path/to/p20 /path/to/p21 /tmp/hdri --runs 20 --size 144 --spp 3 --hdri-stress
```

Mỗi cảnh có một cặp làm nóng và 20 cặp đo luân phiên thứ tự. So SHA-256 của từng cặp PNG sau khi dừng đồng hồ. Hai cảnh có hậu tố hdri dùng tám mẫu môi trường mỗi lần chạm bề mặt đục, với góc xoay 179,75° và −92°. Chỉ so hai bản trong cùng hàng. CPU là tổng thời gian của các luồng, RSS là RAM đỉnh của tiến trình. Tỷ lệ tính từ trung vị chưa làm tròn. [Số liệu từng lượt](trace.json).

| Cảnh | Truy vết (ms) | Chênh lệch | Toàn lệnh (ms) | Chênh lệch | CPU (ms) | RSS (MiB) |
|---|---:|---:|---:|---:|---:|---:|
| atelier | 253.80 → 237.70 | -6.34% | 1167.12 → 1158.74 | -0.72% | 2782.07 → 2688.56 | 80.86 → 81.04 |
| grove | 34.10 → 27.80 | -18.48% | 308.50 → 309.15 | +0.21% | 470.18 → 481.18 | 86.09 → 86.18 |
| bicycle | 53.35 → 55.00 | +3.09% | 305.09 → 314.32 | +3.02% | 622.26 → 623.65 | 25.11 → 25.15 |
| emissive_lights | 52.70 → 53.25 | +1.04% | 110.89 → 113.30 | +2.17% | 459.81 → 472.20 | 14.75 → 14.75 |
| atelier-hdri | 284.60 → 260.45 | -8.49% | 1198.53 → 1185.15 | -1.12% | 3024.60 → 2958.03 | 79.78 → 79.88 |
| emissive_lights-hdri | 71.90 → 68.85 | -4.24% | 120.61 → 118.40 | -1.83% | 570.07 → 543.08 | 14.75 → 14.75 |

120/120 cặp PNG khớp từng byte. Truy vết giảm 4,24–8,49% trên ba cấu hình HDRI, toàn lệnh giảm 0,72–1,83%. Với cảnh nhỏ, chi phí chuẩn bị vẫn lớn. Ba cảnh không dùng HDRI tăng 0,21–3,02% toàn lệnh, trong ngưỡng 5% đề xuất. Dao động truy vết ở Grove không thể quy cho tối ưu HDRI. Cần đo lại trên nhiều máy trước khi suy rộng.

Ảnh Meridian 864 × 864, 24 mẫu tối đa, trung bình 15,362 mẫu, khớp bản lưu P2.0 với SHA-256 `a537d7cadb82c525b3c5908535fc3b4e3f0790d0e4c77452d1e35a29ce8ae85b`. Lượt đơn mất 19.752,7 ms truy vết so với 19.368,8 ms ở lần đo trước. Hai lần chạy khác phiên, chưa có bằng chứng tăng tốc ảnh lớn. Bộ 32 kiểm thử Python, check_smooth_add và test_native_input đều đạt trên Linux. Chưa xác minh CI hoặc GPU.
