# P3.1 · Cọ Grab trong Bob-Pipe

[Cảnh mèo gốm](grab_demo.pipe) dùng bốn bước kéo trên cùng một khối cầu dẹt để tạo vành tai, chóp tai, trán và má. Phần men hồng, mắt và mõm là các chi tiết riêng. Dùng lệnh sau với bản Bob trên nhánh này.

```sh
bob eval --scene --out neko.glb --render neko.png bench/atlas/grab_demo.pipe
```

```text
_base = icosphere(1,5)
_pull = modifier("ears","grab",center=(.7,0,.7),radius=.6,delta=(.12,0,.4),mirror=true)
head = _base | stack([_pull])
```

Cũng có thể viết trực tiếp `head = _base | grab((.7,0,.7),.6,(.12,0,.4),mirror=true)`. Tọa độ tính trên lưới ngay trước bước kéo. Bob dùng Z hướng lên khi tạo hình và đổi sang Y hướng lên khi xuất GLB.

Mỗi đỉnh trong bán kính r dịch theo delta nhân với t²(3−2t), với t = 1−d/r. Đỉnh ngoài vùng giữ nguyên. Với mirror=true, tâm và vector được phản chiếu qua X=0. Hai cọ lấy mẫu cùng vị trí ban đầu và chia tổng vector có trọng số cho max(1, tổng trọng số). Cọ ở chính giữa chỉ áp dụng một lần và yêu cầu delta.x bằng 0.

Giữ nguyên danh sách mặt và số đỉnh. Nên chia nhỏ lưới trước khi kéo. Cọ dùng khoảng cách thẳng nên có thể tác động cả mặt sau của vỏ mỏng. Kéo quá mạnh có thể làm lưới tự xuyên. Chưa có mặt nạ, khoảng cách dọc bề mặt hay thao tác chuột trong bản native.

## Kiểm tra Linux CPU ngày 28/12/2026

```sh
python bench/atlas/check_grab.py "$P31"
python bench/atlas/check_stack.py "$P30" "$P31"
python bench/atlas/core.py "$P30" "$P31" /tmp/bob-controls --runs 20
```

- Bốn phép đối chiếu tọa độ GLB với NumPy đạt, GLB từ stack khớp lệnh trực tiếp. Sáu đầu vào sai bị từ chối.
- Đầu mèo trước và sau giữ 40.962 đỉnh và 81.920 tam giác, lưới kín. Sai số tọa độ lớn nhất khi đối chiếu lại toàn bộ đầu xuất GLB với NumPy dưới 4 × 10⁻⁷ đơn vị. Cả 26 mesh của cảnh qua kiểm tra kín lưới.
- 20 cặp đảo thứ tự sau làm nóng, cùng vật liệu và vị trí. Trung vị eval_ms của phôi là 267,74 ms, đầu có bốn bước Grab là 272,45 ms. Chênh lệch 4,71 ms bao gồm chi phí stack. Không tính render hay ghi tệp.
- 80/80 ảnh đối chứng khớp P3.0. Thay đổi trung vị thời gian toàn lệnh ở atelier +3,68%, grove +2,11%, bicycle −1,66%, emissive_lights +0,95%. Có lượt xem nhanh chạy đồng thời nên chỉ dùng các số này để tham khảo.
