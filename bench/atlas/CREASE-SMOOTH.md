# P3.4 · Crease và Smooth cục bộ

[Cảnh thử mí mắt](eyelid_demo.pipe) dựng một vùng mắt cách điệu. Hai mí là hai tấm lưới có độ dày. Mí trên dùng 36 nét tạo nếp và 20 nét làm mượt. Vân mống mắt, sợi mi và các đốm sáng được dựng bằng hình học. Cảnh chỉ dành cho góc cận này, chưa có cơ chế chớp mắt hoặc mô phỏng giác mạc.

```text
_base = icosphere(1,5)
_fold = modifier("fold","crease",center=(0,0,1),radius=.3,depth=.05,pinch=.2,surface=true)
_polish = modifier("polish","smooth_local",center=(0,0,.95),radius=.32,strength=.65,surface=true)
part = _base | stack([_fold,_polish])
```

- `crease(center,radius,depth,pinch=.28)` kết hợp kéo tiếp tuyến với dịch chuyển ngược pháp tuyến. Depth dương tạo rãnh, âm tạo gờ. Pinch điều khiển độ tụ của các đỉnh và độc lập với độ sâu. Để tắt cả nét, dùng disable của stack.
- `smooth_local(center,radius,strength)` dịch mỗi đỉnh một phần về trung bình các đỉnh kề duy nhất. Strength thuộc [0,1]. Mọi đỉnh dùng cùng trạng thái đầu bước. Lệnh `smooth(angle)` vẫn chỉ đặt góc làm mượt khi đổ bóng.
- Hai cọ hỗ trợ `mirror`, `surface` và `mask` như [Grab](SURFACE.md). Làm mượt lặp lại có thể gây co lưới. Trên tấm mỏng nên dùng bán kính nhỏ vì đường đi dọc cạnh có thể vòng qua mép. Cọ chưa tự ngăn giao cắt.

## Kiểm tra CPU Linux ngày 28/12/2026

```sh
bob eval --scene --out eye.glb --render eye.png bench/atlas/eyelid_demo.pipe
python bench/atlas/check_crease_smooth.py "$P34"
python bench/atlas/check_inflate_pinch.py "$P34"
python bench/atlas/check_grab.py "$P34"
python bench/atlas/check_surface.py "$P34"
python bench/atlas/check_stack.py "$P33" "$P34"
python bench/atlas/core.py "$P33" "$P34" /tmp/bob-controls --runs 20
```

Sáu trường hợp khớp NumPy với sai số tuyệt đối cho phép 10⁻¹⁰ trên OBJ. Lệnh trực tiếp và stack xuất OBJ giống từng byte. Sáu trường hợp đầu vào sai bị từ chối. 80/80 ảnh đối chứng khớp P3.3.

| Mí trên | Thể tích theo đơn vị mô hình³ | Trung vị eval_ms |
|---|---:|---:|
| Phôi | 0,451166 | 32,38 |
| Sau Crease | 0,445877 | 72,84 |
| Sau Smooth cục bộ | 0,446156 | 94,78 |

Đo 20 lượt mỗi cấu hình sau khi làm nóng, đảo thứ tự. Thời gian chỉ tính dựng mí trên, chưa gồm ghi tệp hoặc render. Riêng bước làm mượt tăng thể tích 0,063% so với sau Crease. Toàn bộ quy trình giảm khoảng 1,11% so với phôi. Cả 9.821 đỉnh phía trong giữ nguyên. Kiểm tra hai tam giác mỗi mặt tứ giác của mí trên cho thấy cả 39.280 tam giác giữ tích vô hướng dương với pháp tuyến ban đầu. Phép thử không phát hiện mọi dạng tự xuyên.

GLB của cảnh có 16 mesh kín và 189.664 tam giác. Vân mắt còn đều và nếp mí hơi gợn ở cự ly rất gần. Độ mịn phụ thuộc mật độ lưới và cách chọn đỉnh gần tâm.
