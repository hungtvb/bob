# Bob X P1.5 · Mặt kính Meridian 04 · 27/12/2026

Bob đã có khúc xạ, phản xạ Fresnel và hấp thụ. Tia kiểm tra bóng đổ đi thẳng qua kính để giảm chi phí. Trước đây ở mặt thoát, Bob lấy góc của tia trong không khí làm góc bên trong kính. Điều này khiến một số tia xiên bị chặn hoàn toàn.

Thêm `mat("glass",ior=1.5,slab_shadow=true)` cho tấm kính phẳng hai mặt song song trong không khí. Ở góc tương ứng theo định luật Snell, hai mặt có cùng hệ số phản xạ Fresnel. Tùy chọn này dùng góc ngoài ở cả hai mặt cho tia kiểm tra bóng. Tia camera vẫn khúc xạ như cũ. Mặc định tắt. Không áp dụng cho thấu kính cong, môi trường lồng nhau hoặc nguồn sáng nằm trong kính. Chưa mô phỏng dịch ngang của tia bóng, hội tụ ánh sáng hay phản xạ nhiều lần trong phép xấp xỉ này. Mép vát cũng dùng cùng xấp xỉ.

## Mẫu kiểm tra độc lập

Đèn điểm chiếu qua kính trong lên tấm xám, camera gần vuông góc. Lấy trung bình 8 × 8 pixel ở tâm sau khi giải mã sRGB, tắt khử nhiễu và ánh sáng lóe, chia cho bản bỏ kính. Tính dự đoán bằng tích hệ số truyền qua bốn mặt trên đường đèn → tấm xám → camera. Chỉ số dưới đây là tỷ lệ độ sáng thu được so với không kính.

| Góc đèn | P1.4 | P1.5 bật tùy chọn | Dự đoán |
|---|---:|---:|---:|
| 0° | 84,62% | 84,62% | 84,93% |
| 39,2° | 68,29% | 83,62% | 84,01% |
| 58,5° | 0% | 77,42% | 77,60% |
| 67,8° | 0% | 66,59% | 67,26% |

Bốn ảnh bỏ tham số mới trùng từng byte với P1.4. Bản Linux x86-64 dùng Rattle `-O3 --whole-program`, chế độ unproved. 32/32 kiểm thử Python, native input và smooth_add đạt. Chưa xác minh CI.

## Độ rõ của kim

Mặt kính dày 1,2 mm, chiết suất 1,5. Đáy ở z = 0,98 cm, cao hơn trục kim khoảng 0,4 mm. Vành đỡ và khung giữ hiện diện ở cả hai cảnh. Góc gần thẳng và góc nghiêng khoảng 58° dùng cùng bộ ba đèn studio. Ảnh 640 × 640, 12 mẫu mỗi pixel, 8 lần nảy, bật khử nhiễu. Khi thử góc xiên ban đầu, đèn phản chiếu che kim giờ. Đã dịch camera sang cạnh để giữ phản chiếu ở mép trái. Ở góc thẳng, vùng sáng vẫn che một số vạch phút phía dưới trái.

Lấy 60 điểm dọc dải sáng giữa mỗi kim, từ 28% tới 73% chiều dài. Tính độ sáng tại tâm trừ trung bình hai bên cách 1,3 mm rồi lấy trung vị, thang 255. Tọa độ chiếu qua kính có bù khúc xạ theo Snell. Đây là độ tương phản cục bộ, phụ thuộc cả bánh răng phía sau.

| Góc | Kim giờ mở → kính | Kim phút mở → kính |
|---|---:|---:|
| Thẳng | 181,4 → 171,4 | 206,3 → 189,1 |
| Xiên | 193,6 → 162,9 | 147,8 → 148,8 |

## Tái lập

Chạy với NumPy và Pillow. Các thư mục đích của hai lệnh đầu chưa được tạo trước.

```sh
python tools/atlas/check_crystal.py /path/to/p14 /path/to/p15 /tmp/probes
python tools/atlas/time_crystal.py /path/to/p15 /tmp/watch
for view in front oblique; do
  for mode in open glass; do
    /path/to/p15 eval --render "/tmp/watch/P15-$view-$mode.png" "/tmp/watch/$view-$mode.pipe"
  done
done
python tools/atlas/check_hands.py /tmp/watch
```

Dùng `python tools/atlas/calibre.py --surface --view oblique --crystal glass` để tạo cảnh 1080 × 1080. Chọn `open` để tháo kính hoặc `legacy` để giữ kính với bóng cũ. Không truyền `--crystal` để giữ hình học và số lần nảy của P1.4.

## Hiệu năng

Trung vị 6 lượt mỗi chế độ trên cùng bản P1.5, luân phiên thứ tự và dùng cùng seed trong mỗi vòng. Đo tổng thời gian lệnh gồm ghi PNG, 160 × 160, 2 mẫu và 8 lần nảy.

| Góc | Không kính | Kính bóng cũ | Kính bóng mới |
|---|---:|---:|---:|
| Thẳng | 874 ms | 1.289 ms | 1.192 ms |
| Xiên | 1.017 ms | 1.217 ms | 1.229 ms |

Kính với bóng mới tăng 36,4% và 20,9% so với tháo kính. So với cùng hình học kính dùng bóng cũ, chênh lệch lần lượt −7,5% và +1,0%. Thời gian trên máy dùng chung dao động lớn. Chưa kết luận tăng tốc hay đo RAM đỉnh. Giữ tính năng tùy chọn, theo dõi chi phí khi thử lấy mẫu thích ứng ở P1.6.
