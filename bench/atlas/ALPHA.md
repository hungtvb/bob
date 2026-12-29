# Bob X P3.20 · Vật liệu alpha trên hình học dùng chung

Ngày 29/12/2026. CPU Linux x86-64, Rattle `--unproved -O3 --whole-program`. Tham số `alpha` điều khiển độ đục của cả vật liệu. P3.20 chưa hỗ trợ đọc mặt nạ alpha từ ảnh để cắt viền lá.

## Cách hoạt động

Lệnh `inst(...,shared=true)` chấp nhận vật liệu có alpha dưới 1. Tia camera tiếp tục dùng cùng thứ tự lấy mẫu xác suất. Với tia bóng, nếu phần khúc xạ bằng 0, mỗi mặt chỉ nhân lượng sáng còn lại với `1 - alpha`. Kính màu kết hợp alpha vẫn tính phản xạ Fresnel và hấp thụ. Một lá dạng khối kín có thể bị tia cắt cả mặt vào và mặt ra.

Giữ cơ chế dựng từng bản sao khi có ít nhất ba đỉnh của một vật bán trong suốt chạm sàn tự động. Quy tắc này tránh đổi thứ tự giao điểm do làm tròn. Các giới hạn cũ về vật liệu phát sáng và số tỷ lệ làm mượt vẫn áp dụng.

## Đo đối chứng

[Cảnh cây](canopy.py) gồm 4.900 lá và 880 đoạn thân cành. [Dữ liệu 20 lượt](alpha.csv) dùng `build=0` cho P3.19 và `build=1` cho P3.20. Vòng 0 tắt chia sẻ để lấy ảnh chuẩn trên cả hai bản. Bốn vòng sau bật chia sẻ, đảo thứ tự sau mỗi vòng. Bảng lấy trung vị từng cột của bốn vòng này. Thời gian toàn lệnh gồm đọc cảnh và ghi PNG. Thiết lập 1280 × 720, 12 mẫu mỗi pixel và 6 lần nảy.

| Alpha | Bản | Dựng hình và BVH (ms) | Dò tia (ms) | Toàn lệnh (ms) | RSS đỉnh (MiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| 0,58 | P3.19 | 233,25 | 11 951,90 | 12 701,27 | 242,98 |
| 0,58 | P3.20 | 4,30 | 7 183,60 | 7 738,91 | 177,52 |
| 1 | P3.19 | 3,85 | 4 663,90 | 5 150,65 | 177,51 |
| 1 | P3.20 | 3,90 | 4 680,60 | 5 184,78 | 177,52 |

Với alpha 0,58, thời gian giảm 39,07% và RSS đỉnh giảm 26,94%. Bob dùng 6 mẫu gồm 256 tam giác thay cho 263.360 tam giác khi mở rộng. Với lá đục, thời gian tăng 0,66%. Ảnh PNG khớp SHA-256 theo mức alpha. Kết quả chỉ phản ánh cảnh và máy đo này.

## Kiểm tra lại

Từ thư mục gốc, dùng hai bản Linux cùng cấu hình biên dịch và chọn thư mục kết quả mới.

```sh
python bench/atlas/profile_transmission.py "$P319" "$P320" alpha-results --alpha
python bench/atlas/check_canopy.py "$P320"
for test in check_transmission check_rays check_bvh check_shared check_refit check_lazy
do
    python "bench/atlas/$test.py" "$P319" "$P320"
done
python bench/atlas/canopy.py --shared --alpha 0.58 > tree.pipe
"$P320" eval --size 1280x720 --spp 12 --render tree.png tree.pipe
```

Bài cận cảnh dùng góc nhìn 10 độ và tắt khử nhiễu để so khớp viền lá khi bật và tắt chia sẻ. Các bài kiểm tra khác gồm nhiều lớp alpha, vật chắn đục, alpha với kính, tiếp xúc sàn, và sáu khung hình vừa xoay vừa đổi alpha. Ở 12 mẫu mỗi pixel, ảnh cây vẫn còn nhiễu nhẹ nơi nhiều lá chồng lên nhau.
