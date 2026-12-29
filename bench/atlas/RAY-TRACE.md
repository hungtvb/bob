# Bob X P3.16 · Dò tia trên CPU ở 720p

Ngày 29/12/2026. Linux x86-64, Rattle `--unproved -O3 --whole-program`, 9 luồng, 1280 × 720, 12 mẫu mỗi pixel.

## Thay đổi trong lõi

- Với đèn, bầu trời HDR và tam giác phát sáng, kiểm tra hướng rồi tính độ truyền sáng. Nếu bị che hoàn toàn, bỏ qua phép tính vật liệu. Kính vẫn có thể truyền sáng.
- Tính chung giá trị phản xạ và mật độ lấy mẫu ở cả tia trực tiếp và tia phản xạ. Dùng lại vector bán góc, phân bố GGX và hệ số che khuất phía người nhìn. Giữ ngưỡng 10⁻⁶ riêng cho mật độ ở góc sát bề mặt.

## Kết quả

[Dữ liệu 16 lượt đo](ray_trace.csv) dùng 0 cho P3.15 và 1 cho P3.16. Mỗi cảnh khởi động một lần mỗi bản rồi chạy hai chu kỳ AB, BA. Mỗi ô là trung vị của bốn lần đo. Toàn lệnh gồm cả chuẩn bị cảnh và ghi ảnh. CPU là tổng thời gian các luồng.

| Cảnh | Bản | Dò tia (ms) | Toàn lệnh (ms) | CPU (ms) |
| --- | --- | ---: | ---: | ---: |
| Bicycle | P3.15 | 2 805,20 | 3 391,68 | 22 869,39 |
| Bicycle | P3.16 | 2 591,20 | 3 192,56 | 21 730,52 |
| Emissive Lights | P3.15 | 4 063,15 | 4 647,94 | 31 880,55 |
| Emissive Lights | P3.16 | 3 736,00 | 4 233,17 | 29 894,58 |

Thời gian dò tia giảm 7,63% và 8,05%. Thời gian toàn lệnh giảm 5,87% và 8,92%. Chỉ có bốn lần đo mỗi bản trên mỗi cảnh, nên mức giảm có thể thay đổi theo tải máy.

Ảnh PNG khớp SHA-256 theo cảnh ở cả hai bảng 720p. Kiểm tra thêm 12 tổ hợp vật liệu và độ sâu với HDR tự tạo, 10 ca BVH, 10 ca instance và bốn cảnh preview đều khớp.

Ở preview 128 px, 3 mẫu mỗi pixel, trung vị ba lượt Grove tăng từ 261,89 lên 299,85 ms, Emissive Lights tăng từ 68,29 lên 69,68 ms. [Đo lại Grove 12 lượt mỗi bản](ray_grove.csv) xen kẽ AB, BA cho kết quả 270,24 và 267,70 ms. Riêng dò tia Grove vẫn tăng từ 16,65 lên 18,05 ms. Cần kiểm tra tiếp trên cảnh cây ở độ phân giải cao.

## Thử nghiệm loại bỏ

[Bảng 24 lượt thử riêng](ray_root_trial.csv) so P3.15 (0) với bản có thêm kiểm tra hộp bao gốc BVH (1), ba chu kỳ AB, BA mỗi cảnh. Thời gian toàn lệnh Bicycle từ 3 474,54 xuống 3 472,12 ms, Emissive Lights từ 4 550,63 lên 4 685,58 ms. Không giữ phép kiểm tra này. Các lượt đo ở thời điểm khác nhau có tải CPU khác nhau, nên đối chiếu từng bản với P3.15 trong cùng bảng.

Cột `bvh` đo chuẩn bị hình học và dựng cây. Cột `trace` bao gồm truy vấn cây, bóng, ánh sáng gián tiếp và xử lý hàng ảnh. Các phép đo này chưa tách được thời gian riêng của từng loại tia.

## Tái hiện

Dùng hai bản Linux cùng cấu hình biên dịch. Chạy từ thư mục gốc và chọn thư mục đầu ra mới.

```sh
python bench/atlas/profile_720p.py "$P315" "$P316" hd --cycles 2 --spp 12
python bench/atlas/check_rays.py "$P315" "$P316"
python bench/atlas/check_bvh.py "$P315" "$P316"
python bench/atlas/check_shared.py "$P315" "$P316"
python bench/atlas/core.py "$P315" "$P316" preview --runs 3
```
