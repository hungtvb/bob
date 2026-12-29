# Bob X P3.21 · Khử nhiễu cho tán lá bán trong suốt

Ngày 29/12/2026. Linux x86-64, Rattle `--unproved -O3 --whole-program`, 9 luồng.

## Sử dụng

```text
render(spp=12, denoise=true, denoise_alpha=true)
```

Mặc định `denoise_alpha=false` để giữ ảnh của cảnh cũ. Khi bật, nếu có vật liệu với 0 < alpha < 1, Bob áp dụng cách tính trọng số mới cho toàn ảnh. Vật liệu đục trong cùng cảnh cũng có thể bị ảnh hưởng. Khi tắt khử nhiễu hoặc không có vật liệu bán trong suốt, tùy chọn này không tác động đến ảnh.

## Vì sao cần thay đổi

Nhiều mẫu cùng pixel có thể chạm những lá khác nhau. Trung bình các pháp tuyến khi đó ngắn hơn 1. Bộ lọc cũ nâng tích vô hướng lên lũy thừa 32, khiến ngay cả trọng số của chính pixel trung tâm cũng có thể gần 0. Bộ lọc mới dùng khoảng cách giữa hai pháp tuyến trung bình, với trọng số `max(0, 1 - 0.75 * ||p - q||²)^32`. Hai pháp tuyến giống nhau luôn có trọng số 1. Giữ nguyên số tia, bốn lượt lọc à trous, trọng số màu và độ sáng.

## Đo chất lượng

[Đối chứng](alpha_noise_quality.csv) dùng cùng cây 4.900 lá, alpha 0,58. Hai góc nhìn 36° và 10° ở 256 × 144. Ảnh tham chiếu 256 mẫu mỗi pixel tắt lọc, ảnh thử 12 mẫu mỗi pixel. Chọn hệ số 0,75 sau khi thử 0,25 và 0,50 ở seed mặc định. Kiểm tra thêm seed 17 và 91. Ảnh tham chiếu vẫn có nhiễu và chỉ đại diện cho cảnh này.

RMSE tính trên RGB 8 bit sau khi xuất PNG. Sai số cạnh là trung bình trị tuyệt đối chênh lệch độ lớn gradient luma tại các pixel có gradient tham chiếu trên 25. Phép đo gồm cả cạnh cành và các vùng tương phản mạnh. Cả hai chỉ số càng thấp càng tốt. Bảng lấy trung bình của ba seed.

| Góc | Chỉ số | P3.20 | P3.21 bật lọc alpha | Giảm |
| --- | --- | ---: | ---: | ---: |
| Toàn cảnh | RMSE | 11,30 | 6,93 | 38,68% |
| Toàn cảnh | Sai số cạnh | 12,01 | 8,23 | 31,50% |
| Cận cảnh | RMSE | 17,15 | 11,11 | 35,22% |
| Cận cảnh | Sai số cạnh | 11,76 | 8,12 | 30,90% |

## Đo tốc độ

[Dữ liệu 720p](alpha_noise_speed.csv) gồm một lượt khởi động mỗi chế độ và bốn cặp đo đảo thứ tự, 12 mẫu mỗi pixel. Bản P3.21 mặc định xuất PNG trùng từng byte với P3.20. Bảng dùng trung vị từng cột, bỏ vòng khởi động.

| Bản | Dò tia (ms) | Khử nhiễu (ms) | Toàn lệnh (ms) | RSS đỉnh (KiB) |
| --- | ---: | ---: | ---: | ---: |
| P3.20 | 7 333,90 | 332,25 | 7 832,28 | 181 784 |
| P3.21 bật lọc alpha | 7 154,50 | 336,20 | 7 627,38 | 181 782 |

Bộ lọc mới mất thêm 3,95 ms. Tổng thời gian thấp hơn chủ yếu do dao động ở phần dò tia, chưa đủ căn cứ để kết luận tăng tốc. Ảnh 720p vẫn còn một ít hạt trong vùng lá đan dày. Chưa đo độ ổn định giữa các khung hình.

## Tái hiện

Chạy từ thư mục gốc, dùng hai bản Linux cùng cờ biên dịch và hai thư mục kết quả mới. Kiểm tra chất lượng cần Pillow và NumPy.

```sh
python bench/atlas/profile_alpha_noise.py "$P320" "$P321" speed-results
python bench/atlas/check_alpha_noise.py "$P320" "$P321" quality-results
```
