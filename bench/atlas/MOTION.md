# P3.9 · Chuyển động quanh chốt

Bob-Pipe xử lý `motion` sau khi dựng xong các mesh có tên. Ví dụ quay một thanh quanh đầu trái trong 1 giây ở 30 fps.

```
arm = box(4,.2,.2,at=(2,0,1))
motion("arm",pivot=(0,0,1),rotate=(0,-90*t,0))
```

Trừ pivot, áp dụng scale dương, xoay XYZ theo độ, cộng lại pivot và translate. Bob dùng Z hướng lên. Khi xuất GLB, Bob đổi sang Y hướng lên và ghi quaternion. Mỗi tên có tối đa một khai báo, giữ pivot cố định qua các mẫu. Chọn khoảng quay dưới 180° giữa hai mốc vì trình phát nội suy theo cung ngắn. Nếu hình học cục bộ thay đổi, các morph target của P3.8 vẫn hoạt động cùng các kênh biến đổi. Các part chưa có quan hệ cha con.

## Tái hiện

Chạy từ gốc repo. Bản thử dùng Rattle Linux x86-64 với `--unproved -O3 --whole-program`. Chỉ bước kiểm tra GLB cần Node, Three.js và gltf-validator.

```sh
"$BOB" eval --animate Haul --frames 151 --fps 30 --out Haul.glb bench/atlas/rigid_demo.pipe
tmp=$(mktemp -d)
npm install --prefix "$tmp" three@0.180.0 gltf-validator
cp bench/atlas/check_motion.mjs "$tmp/"
node "$tmp/check_motion.mjs" "$BOB" Haul.glb "$BOB_P38"
python bench/atlas/check_native_glb.py "$BOB"
python bench/atlas/core.py "$BOB_P38" "$BOB" "$tmp/controls" --runs 20
```

## Kết quả CPU ngày 28/12/2026

Hai mẫu đơn quay 90° qua 31 mốc cùng hình học và tâm quay. So tọa độ đỉnh trong Three.js tại từng mốc.

| Mẫu | P3.8 morph (byte) | P3.9 rotation (byte) |
| --- | ---: | ---: |
| Tấm 4 × 2 m quanh bản lề | 46 612 | 3 004 |
| Trống bánh xe 40 cạnh | 370 028 | 15 104 |

Haul là cảnh thử riêng, 19 part, 5 giây, 1 429 716 byte. Kiểm tra 151 mốc của chốt thùng, đầu piston và tâm cùng góc quay các cụm bánh. Có thêm bài thử qua 360°, tái sử dụng key và kết hợp morph với ba kênh biến đổi. Sai số lớn nhất toàn bộ phép đo là 0,43 µm. Validator không báo lỗi hay cảnh báo. Chưa kiểm tra va chạm toàn xe.

Blink trùng từng byte với P3.8. Cả 80 cặp PNG trùng nhau. Trung vị thời gian thực (ms) từ P3.8 sang P3.9 lần lượt là Atelier 1086 → 1147, Grove 284 → 286, Bicycle 306 → 308, Emissive Lights 72 → 73. Cần đo lại riêng Atelier trên máy ít tải trước khi kết luận về tốc độ.
