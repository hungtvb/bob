# P3.6 · Điều khiển lực dọc nét

```text
_arc = [(-.5,0,.86),(0,0,1),(.5,0,.86)]
_force = [(0,0),(.32,.8),(.62,1),(1,.1)]
part = icosphere(1,5) | crease(path=_arc,radius=.14,depth=.038,pressure=_force)
```

Mỗi cặp trong `pressure` gồm vị trí theo chiều dài tích lũy đã chuẩn hóa và lực, đều thuộc [0,1]. Vị trí tăng nghiêm ngặt. Nội suy smoothstep giữa hai mốc giữ độ dốc bằng 0 tại mốc và giữ nguyên giá trị ngoài khoảng đã khai báo. Một mốc tạo lực không đổi. Bỏ tham số để dùng lực tối đa như P3.5.

Grab, Inflate, Pinch, Crease và Smooth cục bộ hỗ trợ lực khi dùng `path`. Lực nhân với độ dịch chuyển sau khi tính trọng số vùng chồng của cọ đối xứng, kết hợp với taper và mask. Lực không thay đổi bán kính. Chưa có kết nối bút cảm ứng. Đường tự cắt vẫn có thể đổi đột ngột giữa các đoạn gần nhất.

## Dựng lại

```sh
bob eval --scene --out eye.glb --render eye.png bench/atlas/pressure_demo.pipe
bob eval --mesh Head.obj --scene --out face.glb --render face.png bench/atlas/pressure_face.pipe
python bench/atlas/check_pressure.py "$P36"
python bench/atlas/core.py "$P35" "$P36" /tmp/bob-controls --runs 20
```

[Mí mắt](pressure_demo.pipe) và [tượng đầu](pressure_face.pipe) là hai cảnh riêng. Head.obj trong Bob-P36-Studies.zip dùng phôi MakeHuman CC0 đã nắn ở [S0.1](../../tools/atlas/SCULPT.md). Để tạo lại từ Portrait.obj của S0.2, chạy `python bench/atlas/cap_portrait.py Portrait.obj Head.obj` với đường dẫn đầu ra mới. Script nối thêm một vòng đỡ và khép 112 cạnh đáy. Bob chia nhỏ một lần rồi áp bốn nét đối xứng ở mày, mí trên, rãnh má và môi. Hai mắt và phần đế là chi tiết riêng. Tượng dùng vật liệu đất sét, chưa có rig hoặc mô phỏng da.

## Kiểm tra CPU Linux ngày 28/12/2026

- So khớp lực trên đường có các đoạn dài khác nhau với NumPy. Kiểm tra độ dốc hai bên mốc cực đại trên mặt phẳng. Năm cọ × hai cách đo khoảng cách × ba mức lực đạt khi bật mask và đối xứng. Mười đầu vào sai bị từ chối.
- Tại X = −0,5 / 0 / 0,5, độ dịch chuyển cực đại theo cột của mí lần lượt là 0,0250 / 0,0463 / 0,0374 đơn vị mô hình. Cả 9.821 đỉnh mặt trong giữ nguyên.
- Đo 20 cặp trên cùng binary, giữ nguyên độ sâu và taper của mẫu P3.6, chỉ bật hoặc bỏ pressure. Trung vị eval của mí trên là 40,84 ms khi lực cố định và 41,55 ms khi lực biến thiên. Số đo không gồm xuất và render. Chênh lệch nhỏ có thể chịu ảnh hưởng từ tải máy.
- Lưới đầu có 70.514 đỉnh, 70.512 mặt tứ giác, không còn cạnh hở. Tích vô hướng pháp tuyến trước và sau dương với 141.024 tam giác kiểm tra. Điều này không loại trừ mọi giao cắt. Cả hai GLB qua bench/check_glb.py. 80/80 PNG đối chứng khớp P3.5.
