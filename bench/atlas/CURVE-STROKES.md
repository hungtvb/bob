# P3.5 · Nét cọ liên tục

[Cảnh thử](curve_demo.pipe) giữ phôi, mắt, camera, vật liệu và ánh sáng của [P3.4](eyelid_demo.pipe). Mí trên chuyển từ 36 nét Crease và 20 nét Smooth cục bộ sang một đường Crease và hai lượt làm mượt dọc cùng đường.

```text
_base = icosphere(1,5)
_arc = [(.6*sin(i/20),0,sqrt(1-.36*sin(i/20)*sin(i/20))) for i in range(-20,21)]
_fold = modifier("fold","crease",path=_arc,radius=.12,depth=.035,pinch=.07,taper=.16,surface=true)
part = stack(_base,[_fold])
```

Thay `center` bằng `path` và truyền các tham số còn lại theo tên. Grab, Inflate, Pinch, Crease và Smooth cục bộ đều dùng được với `mirror`, `surface` và `mask`. Đường cần ít nhất hai điểm 3D khác nhau. Có thể dùng `spline` để lấy mẫu đường cong trước khi gọi cọ.

- Bob chiếu đỉnh lên đoạn gần nhất của đường gấp khúc. Một lần gọi chỉ dịch mỗi đỉnh một lần, kể cả khi đường đi qua cùng chỗ nhiều lần. Muốn cộng dồn, áp dụng lại nét. Điểm lặp và điểm thẳng hàng cùng chiều được rút gọn.
- `taper` mặc định bằng 0. Số dương là chiều dài giảm lực tại mỗi đầu theo đơn vị mô hình. Nếu hai vùng giảm lực chồng nhau, đỉnh giữa đường cũng chịu lực nhỏ hơn.
- Với `surface=true`, các mẫu trên đường chọn đỉnh gần nhất để khởi tạo một lần tìm đường đi ngắn nhất đa nguồn theo cạnh cho mỗi phía. Cả nét dùng chung một bảng kề. Bảng kề không được giữ qua các lần gọi. Tâm cọ và hướng kéo vẫn lấy từ phép chiếu lên đoạn gần nhất.
- Đường phải bám đúng lớp lưới. Điểm quá gần lớp bên kia có thể chọn nhầm đỉnh. Mỗi đoạn dùng tối đa 4.096 khoảng lấy mẫu. Chi phí chiếu vẫn tăng theo tích số đoạn và số đỉnh. Khi có giao điểm, hướng kéo có thể đổi đột ngột. Chưa hỗ trợ vẽ bằng chuột.

## Kiểm tra CPU Linux ngày 28/12/2026

```sh
bob eval --scene --out eye.glb --render eye.png bench/atlas/curve_demo.pipe
python bench/atlas/check_curve.py "$P35"
python bench/atlas/check_crease_smooth.py "$P35"
python bench/atlas/core.py "$P34" "$P35" /tmp/bob-controls --runs 20
```

Đo hai công thức trên cùng binary P3.5, 20 cặp đảo thứ tự sau làm nóng. Thời gian eval chỉ tính mí trên. Các tác vụ khác có chạy đồng thời. Bán kính và độ sâu được điều chỉnh để mức dịch chuyển trung bình tương đương. Đây là so sánh hai cách dựng một mẫu mí cụ thể.

| Chỉ số | Nét điểm | Nét theo đường |
|---|---:|---:|
| Trung vị eval (ms) | 95,31 | 40,60 |
| Trung bình độ dịch chuyển cực đại | 0,045092 | 0,045214 |
| RMS sai phân bậc hai | 0,004677 | 0,00001334 |

Lấy 41 cột giữa lưới trước, từ X = −0,5 đến 0,5. Mỗi cột lấy độ dài dịch chuyển lớn nhất so với phôi. RMS sai phân bậc hai trên chuỗi này đo mức thay đổi đột ngột giữa các cột, có phụ thuộc mật độ lưới. Chỉ số này không đánh giá toàn bộ hình ảnh hoặc độ chân thực của mắt.

Hai bản giữ nguyên 9.821 đỉnh mặt trong và cùng thứ tự mặt. Tích vô hướng của pháp tuyến trước và sau dương trên cả 39.280 tam giác kiểm tra của mí trên. Chưa kiểm tra mọi giao cắt. Đã đối chiếu Grab có taper với NumPy, kiểm tra cả năm cọ trong hai chế độ khi thêm điểm dư, và kiểm tra bảy đầu vào sai.

80/80 PNG đối chứng khớp P3.4. GLB mẫu có 16 mesh kín, 189.664 tam giác.
