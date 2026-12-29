# Bob X P3.14 · Tối ưu dựng BVH trên CPU

Ngày 29/12/2026. Đối chứng P3.12 (`f8dc240`) và P3.13 (`d256e02`). Cả ba binary dùng Rattle trên Linux x86-64, `--unproved -O3 --whole-program`. Các lượt đo dùng CPU 9 luồng, 128 px, 3 mẫu mỗi pixel. Kết quả chỉ mô tả cấu hình thử nghiệm này.

## Đường render được đo

Grove có 1.024 lá, tổng cộng 270.336 tam giác. Giữ nguyên [grove.pipe](grove.pipe) và chế độ mặc định. Trong lần đo sơ bộ 16 lượt, trung vị thời gian dựng cây tăng từ 189,25 lên 195,60 ms, trong khi chuẩn bị hình học cùng ở 23,05 ms. Đây là khâu chiếm nhiều thời gian nhất. Grove không khai báo khớp. Số đo chưa xác định nguyên nhân khiến hai binary cũ chênh lệch.

Bob dùng cùng bộ chia BVH cho tam giác và các bản sao dùng chung hình học. Sau bước tìm biên, P3.14 quét các hộp bao một lượt để phân nhóm cho cả ba trục. Từng trục vẫn có 12 nhóm và giữ thứ tự duyệt X, Y, Z. Khi tính chi phí chia theo diện tích bề mặt (SAH), Bob lưu diện tích nhân số phần tử của nhánh phải. Nhiều ranh giới liên tiếp qua các nhóm rỗng tạo cùng hai tập con nên chỉ cần xét ranh giới đầu tiên. Phép so sánh nhỏ hơn nghiêm ngặt giữ quy tắc chọn khi chi phí bằng nhau.

## Tái hiện

Chạy từ gốc repo. Đặt các biến đường dẫn đến ba binary. Bộ core cần NumPy và Pillow cho cảnh Atelier.

```sh
python bench/atlas/core.py "$P313" "$P314" controls --runs 20
python bench/atlas/check_shared.py "$P313" "$P314"
python bench/atlas/check_bvh.py "$P313" "$P314"
python bench/atlas/grove_profile.py "$P312" "$P313" "$P314" --cycles 7 --out grove.json
```

Bộ đo riêng bỏ một lượt khởi động mỗi bản. Mỗi chu kỳ chạy đủ sáu thứ tự của ba bản để cân bằng vị trí chạy. So khớp SHA-256 ảnh PNG, số luồng và độ phân giải. Mỗi cột là trung vị độc lập theo mili giây. Thời gian toàn lệnh còn bao gồm khởi động, đọc cảnh, ghi file và các chi phí khác.

## Grove · 42 lượt mỗi bản

| Bản | Hình học | Dựng cây | Dò tia | Khử nhiễu | Toàn lệnh |
| --- | ---: | ---: | ---: | ---: | ---: |
| P3.12 | 22,20 | 187,95 | 16,15 | 8,10 | 281,01 |
| P3.13 | 22,40 | 188,35 | 15,90 | 8,10 | 280,45 |
| P3.14 | 22,75 | 161,30 | 16,35 | 8,05 | 255,80 |

So với P3.13, thời gian dựng cây thay đổi -14,36% và thời gian toàn lệnh thay đổi -8,79%. So với P3.12, thời gian toàn lệnh thay đổi -8,97%. Cả 126 ảnh đo khớp từng byte. Xem [dữ liệu từng lượt](grove_bvh.csv).

## Bộ đối chứng · 20 cặp mỗi cảnh

| Cảnh | Toàn lệnh P3.13 | Toàn lệnh P3.14 | Thay đổi | Thay đổi riêng dựng cây |
| --- | ---: | ---: | ---: | ---: |
| atelier | 1084,54 | 1040,41 | -4,07% | -11,14% |
| grove | 311,70 | 282,78 | -9,28% | -17,74% |
| bicycle | 275,65 | 278,99 | 1,21% | -14,17% |
| emissive_lights | 69,34 | 69,69 | 0,50% | -12,33% |

Cả 80 cặp PNG khớp. Thời gian dựng cây giảm trên cả bốn cảnh. Trên Bicycle và Emissive Lights phần này nhỏ, thời gian toàn lệnh vẫn tăng nhẹ. Đã kiểm tra thêm 10 trường hợp chia sẻ hình học và 10 trường hợp BVH có tâm trùng, trải theo một trục, thưa, đối xứng hoặc gần phẳng.
