# Bob X P2.2b · Nhiều nhóm instance

Các lệnh `inst` liên tiếp có thể dùng mẫu, màu, góc xoay và tỉ lệ khác nhau. Mỗi nhóm cần tên riêng và `shared=true`. Kiểm tra hai trường `instances` và `prototypes` trong thống kê render để biết đường chia sẻ đã hoạt động.

```text
_a = sphere(.1,12) | scale(1,.45,.12) | mat(color=(.12,.43,.06))
_b = sphere(.1,12) | scale(1,.65,.13) | mat(color=(.21,.53,.09))
inst(_a,shared=true,at=[(i*.21,0,.2) for i in range(8)],rot=[(0,12,i*31) for i in range(8)])
inst(_b,shared=true,at=[(i*.21,.22,.18) for i in range(8)],scale=[(.7+i*.04,1,.8) for i in range(8)])
```

## Cơ chế và giới hạn

- Một BVH cấp cảnh chứa các bản sao. Mỗi mẫu có BVH tam giác riêng. Tia chuyển sang hệ tọa độ của mẫu qua ma trận nghịch đảo, giữ nguyên tham số khoảng cách. Pháp tuyến hình học và pháp tuyến tô bóng dùng chuyển vị của ma trận nghịch đảo.
- Các bề mặt làm mịn dùng một mẫu cho mỗi tỉ lệ khác nhau trong nhóm để tính lại góc gấp và trọng số theo diện tích. Quá 64 tỉ lệ khác nhau trên một nhóm làm mịn, Bob dùng cách dựng đầy đủ. Nhóm mặt phẳng chia sẻ được một mẫu cho mọi tỉ lệ dương hợp lệ.
- Tính năng tắt mặc định. Tên trùng, sửa hoặc xóa vật thể, thêm part thường, bo mép, vật liệu phát sáng, kính hoặc shader thủ tục đều có thể chuyển toàn cảnh về đường cũ. Hình học có tọa độ cực lớn, tam giác suy biến và cạnh trùng cần kiểm tra thêm.
- Trình đọc vẫn giữ các mesh đã biến đổi cho chỉnh sửa và xuất. Chưa tái sử dụng BVH qua nhiều khung. Chưa đo GPU hoặc CI.

## Thử nghiệm CPU

Đối chứng P2.2 `582d652`, Linux x86-64, 9 luồng, Rattle `-O3 --whole-program --unproved`. Chạy từ gốc repo với thư mục đầu ra mới.

```sh
python bench/atlas/check_shared.py /path/to/p22 /path/to/p22b
python bench/atlas/check_batches.py /path/to/p22 /path/to/p22b
python bench/atlas/batches.py /path/to/p22 /path/to/p22b /tmp/batches
python bench/atlas/batches.py /path/to/p22 /path/to/p22b /tmp/motion --motion
python bench/atlas/core.py /path/to/p22 /path/to/p22b /tmp/control --runs 20
```

[Số liệu 20 cặp](batches.json) sau một cặp làm nóng, đảo thứ tự chạy. Cảnh tổng hợp gồm sáu kiểu lá bằng cầu dẹt với màu và hình dáng khác nhau, 176 lá mỗi kiểu. P2.2 dựng đầy đủ. P2.2b bật chia sẻ. Preview 128 × 128, 3 mẫu, mỗi lệnh khởi động tiến trình mới.

| Trung vị | P2.2 | P2.2b |
|---|---:|---:|
| Tam giác lưu trong renderer | 278.784 | 1.584 |
| Chuẩn bị hình học và BVH | 293,50 ms | 2,05 ms |
| Truy vết | 17,60 ms | 13,70 ms |
| Toàn lệnh | 365,78 ms | 74,08 ms |
| RSS đỉnh | 84,50 MiB | 21,71 MiB |

20/20 cặp PNG giống từng byte. Toàn lệnh giảm 79,75% và RAM đỉnh giảm 74,31%. Lợi ích chủ yếu đến từ dựng hình học và BVH. Không ngoại suy tỉ lệ này cho ảnh lớn.

Camera đi một vòng quanh 96 lá trong 120 khung ở 72 × 72, 2 mẫu. SHA-256 khớp ở từng khung giữa hai bản. Điều này kiểm tra sai khác do thay đổi renderer, không loại trừ nhiễu thời gian vốn có ở bản gốc.

## Hồi quy và RAM đầu vào

- Đo riêng `eval --quiet` không xuất ảnh, 20 cặp 1.056 lá. Trung vị RSS của cả tiến trình tăng từ 13.952 lên 15.112 KiB. Số liệu gồm chi phí CLI và không tách được dung lượng cấp phát riêng của parser. Các phép đo RSS dùng Linux wait4.
- Tắt chia sẻ, 80/80 cặp PNG khớp. Thời gian toàn lệnh Meridian giảm 3,27%, Grove tăng 1,03%, Bicycle giảm 3,15%, Emissive Lights tăng 0,88%. Mức tăng dưới ngưỡng 5%.
- Bật chia sẻ cả hai bản ở Grove 1.024 lá, 20/20 cặp khớp, trung vị 67,13 → 65,76 ms.
- Đạt 10 ca check_shared, 4 ca check_batches gồm làm mịn sau biến đổi, trùng tên, bo cạnh và vượt giới hạn tỉ lệ. 35 kiểm thử Python, smooth_add và test_native_input đạt.
