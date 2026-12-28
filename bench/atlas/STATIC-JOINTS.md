# P3.11 · Khớp trong GLB tĩnh

Xuất toàn cảnh bằng Bob X để giữ cây cha con và tâm quay của các phần có lệnh `motion`. GLB tĩnh dùng tư thế ở khung 0, không có clip.

```sh
"$BOB" eval --scene --out Excavator.glb bench/atlas/excavator.pipe
```

Trong Three.js, sau khi GLTFLoader đọc file, thử xoay cần chính quanh chốt. Cần phụ và gầu đi theo. Đế xích đứng yên.

```js
const boom = gltf.scene.getObjectByName('BOOM');
boom.rotateZ(15 * Math.PI / 180);
gltf.scene.updateMatrixWorld(true);
```

Chuyển động này chỉ áp dụng cho nhánh BOOM. Xi-lanh nối hai nhánh cần cập nhật riêng khi chỉnh bằng tay. Các biểu thức điều khiển piston trong Bob-Pipe không chạy trong GLB tĩnh.

Khi bỏ `--scene`, Bob vẫn xuất phần cuối ở tọa độ thế giới. OBJ, STL, thống kê và ảnh render dùng tọa độ thế giới kể cả khi xuất cùng GLB. GLB động và tĩnh dùng chung mã ghi cây khớp.

## Tái hiện

Chạy từ gốc repo với hai bản build Linux x86-64 cùng tùy chọn Rattle `--unproved -O3 --whole-program`. BOB là P3.11, P310 là bản đối chứng.

```sh
tmp=$(mktemp -d)
npm install --prefix "$tmp" three@0.180.0 gltf-validator
cp bench/atlas/check_static.mjs "$tmp/"
"$BOB" eval --animate Dig --frames 181 --fps 30 --out "$tmp/Dig.glb" bench/atlas/excavator.pipe
node "$tmp/check_static.mjs" "$BOB" "$P310" bench/atlas/excavator.pipe "$tmp/Dig.glb"
python bench/atlas/core.py "$P310" "$BOB" "$tmp/controls" --runs 20
```

## Kết quả ngày 28/12/2026

- 31 mesh, 875 992 byte. Đối chiếu tọa độ đỉnh với clip và bản tĩnh P3.10 ở các khung 0, 16, 45, 60, 90, 111, 136, 165 và 180. Sai số lớn nhất toàn bài dưới 0,48 µm. Validator không báo lỗi hoặc cảnh báo.
- Kiểm tra xoay BOOM trực tiếp, khai báo con trước cha, scale không đều, hai file GLB cùng lượt, xuất riêng phần cuối và xuất chung với OBJ, STL, PNG.
- Dig, Haul, Blink và ảnh máy xúc 1280 × 720 trùng từng byte với P3.10.
- 80/80 cặp PNG trùng nhau. Trung vị Atelier 128 px, 3 spp tăng từ 1114,46 lên 1132,84 ms (+1,65%). Grove và Bicycle giảm dưới 1%, Emissive Lights tăng dưới 1%. Đây là kết quả của một lượt đo trên máy dùng chung.
