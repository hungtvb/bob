# Bob X P3.19 · Bóng xuyên qua hình học dùng chung

Ngày 29/12/2026. Linux x86-64, Rattle `--unproved -O3 --whole-program`, 9 luồng.

## Thay đổi

Khi bật `inst(...,shared=true)`, vật liệu có `transmission` và alpha bằng 1 có thể dùng chung hình học. Những điều kiện khác của bộ dựng vẫn áp dụng, gồm giới hạn số mẫu làm mượt và việc loại trừ vật liệu phát sáng. Alpha dưới 1 vẫn dùng đường mở rộng.

Trước đây, truy vấn bóng trên các bản sao dừng ở vật chắn đầu tiên. Nay Bob giữ một hệ số truyền RGB cho toàn bộ tia đến nguồn sáng, nhân thêm độ truyền qua từng mặt. Tia dừng khi gặp vật đục hoặc cả ba kênh dưới 0,001. Tia camera và tia phản xạ vẫn lấy giao điểm gần nhất.

Để tính phản xạ Fresnel, Bob đưa pháp tuyến về hệ tọa độ thế giới bằng ma trận nghịch đảo chuyển vị và dùng hướng tia ban đầu. Hướng tia cục bộ giữ nguyên độ dài sau phép biến đổi để tham số giao điểm vẫn là khoảng cách trong thế giới khi tính hấp thụ. Đây vẫn là mô hình bóng truyền thẳng của Bob, chưa mô phỏng đường cong khúc xạ hội tụ.

## Đối chứng

[Cảnh P3.18](CANOPY.md) gồm 4.900 lá và 880 đoạn thân cành. [Dữ liệu đo](transmission.csv) dùng `build=0` cho P3.18 và `build=1` cho P3.19. Vòng 0 tắt chia sẻ để lấy ảnh chuẩn. Vòng 1–4 bật chia sẻ, đảo thứ tự hai bản sau mỗi vòng. Thời gian toàn lệnh gồm đọc cảnh và ghi PNG. Mỗi cột là trung vị bốn lượt, 1280 × 720, 12 mẫu mỗi pixel.

| Vật liệu | Bản | Dựng hình và BVH (ms) | Dò tia (ms) | Toàn lệnh (ms) | RSS đỉnh (MiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| Lá truyền sáng | P3.18 | 226,55 | 6 770,95 | 7 530,88 | 242,91 |
| Lá truyền sáng | P3.19 | 4,55 | 4 531,35 | 5 024,74 | 177,51 |
| Lá đục | P3.18 | 3,90 | 4 291,65 | 4 763,82 | 177,45 |
| Lá đục | P3.19 | 3,80 | 4 361,10 | 4 826,08 | 177,52 |

Với lá truyền sáng, thời gian giảm 33,28% và RSS đỉnh giảm 26,92%. P3.18 mở rộng thành 263.360 tam giác. P3.19 dùng 6 mẫu gồm 256 tam giác, đặt 5.780 lần. Cả 20 ảnh khớp SHA-256 theo từng vật liệu. Kết quả chỉ phản ánh cảnh thử và máy đo này.

Với lá đục, trung vị toàn lệnh tăng 1,31% (62 ms). Bốn lượt mỗi bản chưa đủ để phân biệt mức chênh nhỏ này với dao động của máy đo.

## Tiếp xúc với mặt đất

Bob đặt sàn tự động ở đáy hình học. Khi một vật truyền sáng có ít nhất ba đỉnh cùng chạm sàn, sai số biến đổi tia sang tọa độ cục bộ có thể làm thay đổi thứ tự giao điểm. P3.19 giữ phép tính của P3.18 bằng cách mở rộng cả cảnh đó. Điều kiện này có thể áp dụng cả khi ba đỉnh không thuộc cùng một mặt. Tắt sàn tự động hoặc kê kính cao hơn sàn sẽ tránh trường hợp này. Cả cảnh kính chạm sàn và kính kê cao đều được so với P3.18.

Các bài thử khác kiểm tra nhiều lớp kính, đổi thứ tự lô có vật đục, hấp thụ theo chiều sâu, biến đổi không đồng đều, mặt cong, alpha và sáu khung hình vừa xoay vừa đổi vật liệu.

## Tái hiện

Dùng hai binary cùng cờ biên dịch. Từ thư mục gốc, chọn thư mục đầu ra chưa tồn tại.

```sh
python bench/atlas/profile_transmission.py "$P318" "$P319" transmission-results
python bench/atlas/check_transmission.py "$P318" "$P319"
python bench/atlas/check_canopy.py "$P319"
for test in check_shared check_rays check_bvh check_refit check_lazy
do
    python "bench/atlas/$test.py" "$P318" "$P319"
done
```

Để dựng riêng cây lá truyền sáng với tính năng này, chạy hai lệnh sau.

```sh
python bench/atlas/canopy.py --transmit --shared > tree.pipe
"$P319" eval --size 1280x720 --spp 12 --render tree.png tree.pipe
```
