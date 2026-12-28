# P3.3 · Inflate và Pinch trong Bob-Pipe

[Cảnh mèo gốm](ear_demo.pipe) tạo lòng tai ngay trên lưới đầu của P3.1. Hai nét Inflate âm tạo hõm, một nét dương nâng vành tai, Pinch thu nếp. Cả bốn nét đều phản chiếu qua X=0. Đổi màu men và ánh sáng để thấy rõ phần lõm.

```text
_base = icosphere(1,5)
_dent = modifier("dent","inflate",center=(0,0,1),radius=.45,amount=-.12)
_fold = modifier("fold","pinch",center=(0,0,.88),radius=.44,strength=.28)
part = _base | stack([_dent,_fold])
```

- `inflate(center,radius,amount)` dịch đỉnh theo pháp tuyến. Lượng dịch tối đa tính theo đơn vị mô hình. Dấu dương đẩy ra ngoài khi mặt có thứ tự đỉnh hướng ra ngoài.
- `pinch(center,radius,strength)` chiếu vector hướng về tâm cọ lên mặt phẳng tiếp tuyến từng đỉnh rồi nhân với hệ số không đơn vị. Dấu âm đẩy ra xa tâm.
- Cả hai nhận `mirror`, `surface` và `mask` như [Grab](SURFACE.md). Mỗi bước tính lại pháp tuyến từ tổng vector diện tích các mặt kề trước khi dịch đỉnh. Đỉnh có tổng pháp tuyến bằng không đứng yên. Grab bỏ qua việc tính pháp tuyến.
- Chưa có chống tự xuyên. Thử các nét nhẹ rồi tăng dần. Pinch mạnh có thể làm gập lưới. Hãy bật `surface=true` khi hai lớp gần nhau và kiểm tra vùng tác động trên lưới thưa.

## Kiểm tra CPU Linux ngày 28/12/2026

```sh
bob eval --scene --out neko.glb --render neko.png bench/atlas/ear_demo.pipe
python bench/atlas/check_inflate_pinch.py "$P33"
python bench/atlas/check_grab.py "$P33"
python bench/atlas/check_surface.py "$P33"
python bench/atlas/check_stack.py "$P32" "$P33"
python bench/atlas/core.py "$P32" "$P33" /tmp/bob-controls --runs 20
```

Tám trường hợp đối chiếu tọa độ GLB với NumPy đạt ở sai số tuyệt đối 5 × 10⁻⁷. Kiểm tra cả hai dấu, hai cách tính khoảng cách, vùng đối xứng chồng nhau và mặt nạ. GLB từ stack khớp từng byte với lệnh trực tiếp. Mười hai đầu vào sai bị từ chối.

Đầu mèo giữ 40.962 đỉnh và 81.920 tam giác. Không tam giác nào suy biến hay đổi hướng quá 90° so với phôi. Phép thử này chưa loại trừ mọi giao cắt. Cả 25 mesh của cảnh đều kín.

Đo riêng sau khi kết thúc các bài đối chứng, 20 cặp đảo thứ tự sau làm nóng. Trung vị eval_ms của đầu gốc là 264,08 ms, thêm bốn nét là 268,83 ms. Chênh lệch 4,75 ms gồm cả chi phí stack, chưa tính xuất và render. Lần đo có tác vụ chạy đồng thời cho chênh lệch 5,99 ms. 80/80 ảnh đối chứng khớp P3.2. Một số lượt đối chứng chạy cùng tác vụ khác nên không dùng để kết luận tăng tốc.
