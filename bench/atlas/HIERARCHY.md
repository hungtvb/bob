# P3.10 · Khớp cha con trong Bob X

`motion` nhận thêm `parent` là tên mesh. Các chốt và hình học dùng cùng hệ tọa độ ở tư thế ban đầu. Chuyển vị, góc xoay và tỷ lệ của con được áp dụng trong hệ tọa độ cha. Thứ tự khai báo tự do. Cha đứng yên có thể bỏ lệnh motion.

```
arm = box(2,.3,.3,at=(2,0,1))
tip = box(.3,.3,1,at=(3,0,.5))
motion("tip",parent="arm",pivot=(3,0,1),rotate=(0,30*t,0))
motion("arm",pivot=(1,0,1),rotate=(0,-45*t,0))
```

Bob trừ tọa độ chốt khỏi các đỉnh rồi tính độ lệch chốt con so với chốt cha. Renderer nhân ma trận từ gốc xuống và dùng lại kết quả của các nhánh chung. GLB xuất bằng `--animate` ghi children và chỉ liệt kê các gốc trong scene. Xuất tĩnh vẫn áp trực tiếp ma trận lên đỉnh. Một phần có tối đa một cha cố định. Bộ kiểm tra từ chối tên thiếu, vòng lặp và đổi cha trong clip.

## Tái hiện bằng CPU Linux

Dùng cùng cấu hình build và thư viện kiểm thử như [P3.9](MOTION.md). BOB trỏ tới bản P3.10. BOB_P38 trỏ tới bản đối chứng. Chạy từ gốc repo.

```sh
"$BOB" eval --animate Dig --frames 181 --fps 30 --out Dig.glb bench/atlas/excavator.pipe
"$BOB" eval --animate Haul --frames 151 --fps 30 --out Haul.glb bench/atlas/rigid_demo.pipe
tmp=$(mktemp -d)
npm install --prefix "$tmp" three@0.180.0 gltf-validator
cp bench/atlas/check_motion.mjs "$tmp/"
node "$tmp/check_motion.mjs" "$BOB" Haul.glb "$BOB_P38" Dig.glb
python bench/atlas/core.py "$BOB_P38" "$BOB" "$tmp/controls" --runs 20
```

## Đo ngày 28/12/2026

- Dig có 31 mesh, 906 624 byte, 6 giây. Three.js kiểm tra 181 mốc của thân, cần, gầu và hai cụm piston. Hai dải xích chạm đất. Khoảng hở nhỏ nhất của gầu là 18 mm sau khi chỉnh thời điểm nâng. Chưa mô phỏng đất hay kiểm tra mọi va chạm giữa các bộ phận.
- Kiểm tra bổ sung gồm khai báo con trước cha, cha tĩnh, scale không đều kết hợp morph và nhánh sai. Sai số lớn nhất của cả bộ kiểm tra dưới 0,43 µm. Validator không báo lỗi hoặc cảnh báo.
- Haul và Blink khớp từng byte với P3.9. Các cảnh đối chứng khớp 80/80 cặp PNG với P3.8. Trung vị Atelier ở 128 px, 3 spp là 1091,86 ms với P3.8 và 1097,43 ms với P3.10. Chênh lệch 0,51% trong lần đo này chưa đủ kết luận về các cảnh khác.
