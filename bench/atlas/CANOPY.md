# Bob X P3.18 · Tán cây nhiều tầng

Ngày 29/12/2026. Linux x86-64, Rattle `--unproved -O3 --whole-program`, 9 luồng. [Trình tạo cảnh](canopy.py) viết lệnh Pipe cho Bob X với seed 318. Bob dựng hình và render. Cảnh thử có 5 tầng tán, 880 đoạn thân cành, 4.900 lá thuộc 4 nhóm hình dáng và màu sắc, hai đèn diện tích, mặt đất và bầu trời. Lá là khối ellipsoid dẹt. Tham số truyền sáng của Bob mô phỏng khúc xạ qua khối mỏng, chưa mô phỏng tán xạ bên trong mô lá.

## Dùng chung hình học

[Đo bốn cấu hình](canopy.csv) ở 1280 × 720, 12 mẫu mỗi pixel, tối đa 6 lần nảy. Mỗi cấu hình xuất hiện một lần ở từng vị trí trong bốn vòng đo. Bảng dùng trung vị độc lập của bốn lượt bản thường, tính cả lượt đầu. Toàn lệnh gồm đọc Pipe và ghi PNG. Không tính thời gian tạo mã Pipe.

- Lá đục với `shared=true` dùng 6 mẫu hình học có tổng cộng 256 tam giác, đặt 5.780 lần.
- Với `transmission=0.38`, Bob mở rộng toàn cảnh thành 263.360 tam giác kể cả khi yêu cầu dùng chung. Đây là cơ chế bảo toàn độ truyền sáng của bóng. Đường dùng chung hiện chỉ trả kết quả có vật chắn hay không.
- Khi thêm `smooth(38)`, số tỷ lệ khác nhau trong một lô vượt giới hạn 64 mẫu làm mượt. Bob cũng mở rộng hình học. Bài kiểm tra nhanh tách trường hợp này khỏi phép đo 720p.

| Lá và yêu cầu dùng chung | Chuẩn bị BVH (ms) | Dò tia (ms) | Toàn lệnh (ms) | RSS đỉnh (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Đục, tắt | 245,65 | 6 591,60 | 7 436,06 | 241,18 |
| Đục, bật | 3,85 | 4 263,35 | 4 766,55 | 177,45 |
| Truyền sáng, tắt | 226,65 | 6 831,50 | 7 620,42 | 241,18 |
| Truyền sáng, bật | 225,40 | 6 794,15 | 7 556,85 | 242,91 |

Với lá đục, dùng chung giảm thời gian toàn lệnh 35,90% và RSS đỉnh 26,43%. Ảnh PNG khớp SHA-256 theo từng vật liệu trên cả 24 lượt.

## Truy vấn tia

Bản có đồng hồ đo chạy hai lượt mỗi cấu hình. Thời gian là trung bình hai lượt, cộng dồn trên các luồng, bao gồm chi phí đo. Không cộng các cột này vào thời gian toàn lệnh. Truy vấn sau lần nảy đầu chỉ tính giao điểm chính, chưa tính chi phí đánh giá vật liệu.

| Lá và yêu cầu dùng chung | Camera (ms) | Sau lần nảy đầu (ms) | Bóng (ms) | Số tia bóng | Tỷ trọng bóng trong ba nhóm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Đục, tắt | 4 204,56 | 20 077,63 | 23 250,78 | 21 177 711 | 48,92% |
| Đục, bật | 3 361,40 | 12 856,27 | 11 357,01 | 21 177 711 | 41,19% |
| Truyền sáng, tắt | 4 317,65 | 19 618,83 | 26 395,49 | 19 538 413 | 52,44% |
| Truyền sáng, bật | 4 312,60 | 19 697,36 | 26 728,28 | 19 538 413 | 52,68% |

## Tái hiện

Dùng bản thường và bản đo riêng từ cùng mã nguồn, cùng cờ biên dịch. Áp dụng `git apply bench/atlas/ray_times.patch` ở bản sao dành cho đo thời gian truy vấn trước khi biên dịch. Đặt đường dẫn hai binary vào `BASE` và `TIMED`. Chạy từ thư mục gốc, chọn thư mục kết quả mới.

```sh
python bench/atlas/check_canopy.py "$BASE"
python bench/atlas/profile_canopy.py "$BASE" "$TIMED" canopy-results
python bench/atlas/canopy.py --shared > tree.pipe
"$BASE" eval --size 1280x720 --spp 12 --render tree.png tree.pipe
python bench/atlas/canopy.py --transmit > transmitting.pipe
"$BASE" eval --size 1280x720 --spp 12 --render transmitting.png transmitting.pipe
```

Chưa thay đổi lõi render. Bước tiếp theo là thử dùng chung hình học cho lá truyền sáng, tích lũy độ truyền của các giao điểm trước đèn và kiểm tra cả trường hợp có cành đục chắn phía sau. Cần đối chiếu ảnh và thời gian trước khi bật tính năng.
