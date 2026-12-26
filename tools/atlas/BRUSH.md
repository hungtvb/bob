# Meridian 04 · P1.2 · 27/12/2026

Bob đã có phản xạ GGX bất đẳng hướng qua `aniso`. Trước đây không thể xoay hướng phản xạ riêng cho từng vật liệu. Đây là giới hạn điều khiển. Chưa phát hiện lỗi tính độ nhám.

`mat(metallic=.91,roughness=.245,aniso=.82,brush_angle=90)` xoay hai trục trong mặt phẳng tiếp tuyến quanh pháp tuyến bề mặt. Góc tính bằng độ, chu kỳ 180°. Bob tính sin và cos khi đọc vật liệu, dùng cùng hệ trục cho hàm phản xạ, mật độ xác suất và lấy mẫu. Mặc định 0°. Khi aniso bằng 0 thì góc không ảnh hưởng đến hình. Hướng phụ thuộc pháp tuyến, chưa đi theo UV hoặc đường phay, chưa hỗ trợ xuất hướng sang GLB.

## Đối chứng

Hai bản Linux x86-64 biên dịch trực tiếp bằng Rattle với `-O3 --whole-program`, chế độ unproved. Bản gốc theo cây nguồn của commit 9d5420b. Chưa xác minh bằng CI cho nhánh này.

- Cầu 192 × 192, 5 mẫu, đèn cố định. 0° và 180° trùng bản gốc từng byte, 90° đổi vệt phản xạ. Khi aniso bằng 0, ảnh 0° và 35° trùng nhau.
- Cùng đèn, thép 0° và 90° ở độ nhám 0,245 cho hai vệt khác hướng. Vàng hồng 35° ở độ nhám 0,40 cho vệt rộng hơn 0,25. Đã xem ảnh và kiểm tra khác biệt byte. Chưa định lượng sai số vật lý.
- Meridian 04 ở 420 × 420, 6 mẫu. Hai góc giữ nguyên từng byte khi giữ vật liệu cũ. Bật `--brushed` đổi cả aniso và góc, giữ độ nhám. Thép dùng 0,82 và 90°, vàng hồng dùng 0,65 và 35°.
- 32/32 kiểm thử Python, smooth_add và native input đạt.

Trung vị 20 lượt mỗi bản, đảo thứ tự từng cặp, cùng cảnh cũ 160 × 160 với 2 mẫu. Đo toàn bộ lệnh kể cả ghi PNG.

| Góc | Gốc (ms) | Mới (ms) | Thay đổi |
|---|---:|---:|---:|
| Hero | 720,21 | 691,63 | −3,97% |
| Macro | 886,59 | 845,25 | −4,66% |

Cả hai nằm trong ngưỡng tăng tối đa 5% đề xuất. Chưa kết luận tăng tốc chung. Chưa đo RAM đỉnh, chi phí bật hiệu ứng hoặc thời gian lặp lại ở 1080 × 1080. Ảnh hero 1080 × 1080, 14 mẫu chỉ để xem chất lượng.

## Tái lập từ thư mục gốc

```sh
python tools/atlas/check_brush.py /path/to/old/bob /path/to/new/bob /tmp/meridian-check --runs 20
python tools/atlas/calibre.py --view hero --brushed > hero.pipe
/path/to/new/bob eval --render hero.png hero.pipe
```

Dùng thư mục kết quả chưa tồn tại. Đổi hero thành macro để xem cận cảnh.
