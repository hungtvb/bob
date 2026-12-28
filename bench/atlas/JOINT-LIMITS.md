# P3.13 · Giới hạn góc và hành trình

Trong [máy xúc](excavator.pipe), lệnh motion khai báo trục quay cục bộ và khoảng góc cho phép. Lệnh hydraulic giới hạn khoảng cách giữa tâm hai chốt trong hệ tọa độ của cha.

```
motion("BOOM",parent="UPPER_BODY",pivot=_a,rotate=(0,_lift,0),hinge=("y",-38,0))
hydraulic("LIFT","ROD",parent="UPPER_BODY",target="BOOM",base=(1.48,0,1.27),tip=(2.36,0,3.4),stroke=(2.27,2.74))
```

- Hinge nhận một trong ba trục x, y, z và hai góc tăng dần trong [−180°, 180°]. Góc quanh hai trục khác phải bằng 0.
- Stroke nhận hai khoảng cách dương tăng dần. Target phải có hinge. Cả hai tùy chọn đều giữ nguyên cách xử lý cũ khi bỏ qua.
- Bob từ chối tư thế vượt giới hạn tại các mẫu được tính. Các giới hạn phải cố định suốt clip. Nếu dùng ít key, các tư thế nội suy giữa hai key chưa được bộ xuất kiểm tra liên tục.
- GLB lưu bobHinge và bobHydraulic.stroke trong extras. Trục +Y của Bob đổi thành −Z của glTF, hai biên góc đảo dấu và đổi thứ tự.
- [Bộ điều khiển Three.js](../../tools/atlas/hydraulics.mjs) chặn góc ở biên đầu tiên khi kéo. Với hai chốt cố định và một trục quay, bình phương khoảng cách có dạng c + a cos θ + b sin θ. Chia cung tại các cực trị rồi tìm nghiệm trên từng đoạn đơn điệu giúp tránh nhảy qua vùng cấm. Đọc rig.limits sau rig.update() để biết bộ phận, góc thực và lý do giới hạn. Trình xem GLB thông thường không thực thi quy tắc này.
- Các con số dùng để thử mô hình. Chưa mô phỏng lực, biến dạng, tiếp xúc với mặt đất hoặc va chạm giữa các mesh.

## Kiểm tra ngày 28/12/2026

Chạy các lệnh trong [HYDRAULICS.md](HYDRAULICS.md) với binary P3.13. Dùng `python bench/atlas/core.py "$P312" "$P313" controls --runs 20` để đo lại tốc độ.

| Thao tác trên demo | Điểm dừng |
| --- | --- |
| Cần chính 38° | 28,9° tại 2,740 m |
| Cần phụ −36° | −27,0° tại 2,600 m |
| Cần phụ 36° | 25,2° tại 2,100 m |
| Gầu ±60° | ±45° |

Thử trên Chromium ở 1050 × 650 và 390 × 830. Qua 361 tư thế chỉnh tay và 361 mốc phát clip, sai số chốt dưới 0,27 µm. Kiểm tra cả trường hợp kéo qua vùng cấm và đổi hướng sau khi dừng. Kiểm tra GLB tĩnh ở 9 tư thế × 31 mesh, cũng như đọc lại GLB P3.12.

80/80 cặp PNG trùng nhau. Trung vị Atelier tăng 0,67%, Grove tăng 2,46% so với P3.12. Đo riêng Grove 128 px, 3 spp, bỏ 2 lượt đầu, đảo thứ tự theo cặp trong 40 lượt tiếp theo cho kết quả 278,63 → 291,67 ms (+4,68%). 40/40 cặp ảnh này trùng nhau. Chưa xác định nguyên nhân chậm.
