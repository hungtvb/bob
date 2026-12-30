# P3.12 · Liên kết thủy lực

Ba khai báo trong [máy xúc](excavator.pipe) thay cho các công thức xoay thủ công. Bob tính lại hai đầu chốt khi dựng hình và khi lấy mẫu hoạt ảnh.

```
hydraulic("LIFT","ROD",parent="UPPER_BODY",target="BOOM",base=(1.48,0,1.27),tip=(2.36,0,3.4))
```

- Dựng thân từ gốc theo +Z và cần piston từ gốc theo −Z. Dùng hai mesh riêng chưa được gán motion. Hai chốt khai báo trong tọa độ nghỉ của Bob, đơn vị mét.
- Target là con trực tiếp của parent. Thân và piston dùng chung hệ tọa độ của parent. Bob áp scale, rotation và translation của target để tìm đầu piston rồi hướng cả hai mesh theo đường nối chốt.
- Tránh hai chốt trùng nhau. Công cụ tính vị trí và hướng. Người dựng chọn chiều dài ống và hành trình. Có giới hạn góc và hành trình tùy chọn. Chưa có xử lý va chạm tự động.

## Điều khiển trong Three.js

GLB xuất bằng `--scene` hay `--animate` có trường `extras.bobHydraulic` trên node thân xi-lanh. Phiên bản 1 lưu chỉ số node rod và target, base theo parent, tip theo target, tất cả đã đổi sang Y hướng lên. GLTFLoader đọc được cả khi tên mesh bị sửa. Để cập nhật ngoài clip, gắn bộ điều khiển vào kết quả gốc của GLTFLoader.

```js
import { bindHydraulics } from './hydraulics.mjs';
const rig = bindHydraulics(gltf);
function frame(dt) {
    mixer?.update(dt);
    // Áp dụng các góc điều khiển bằng tay ở đây.
    rig.update();
    renderer.render(scene, camera);
}
```

Gọi update sau khi chỉnh khớp và trước khi vẽ. Trình xem GLB tiêu chuẩn vẫn phát được clip đã xuất. Khi người dùng tự chỉnh khớp, trình xem phải có bộ điều khiển để đọc liên kết. Nếu đóng gói lại GLB bằng công cụ khác, giữ nguyên chỉ số node hoặc cập nhật liên kết tương ứng.

## Dựng demo ngoại tuyến và kiểm tra

Chạy từ thư mục gốc với BOB trỏ đến binary P3.12.

```sh
tmp=$(mktemp -d)
npm install --prefix "$tmp" three@0.180.0 gltf-validator esbuild@0.25.12
cp tools/atlas/fourbar.mjs tools/atlas/*hydraulic*.mjs bench/atlas/check_hydraulics.mjs "$tmp/"
"$BOB" eval --scene --out "$tmp/Static.glb" bench/atlas/excavator.pipe
"$BOB" eval --animate Dig --frames 181 --fps 30 --out "$tmp/Dig.glb" bench/atlas/excavator.pipe
node "$tmp/check_hydraulics.mjs" "$BOB" "$tmp/Static.glb" "$tmp/Dig.glb"
node "$tmp/build-hydraulic-demo.mjs" "$tmp/Static.glb" "$tmp/Demo.html"
```

Khi dùng lại check_static.mjs với P3.10, truyền thêm đường dẫn đến bản excavator.pipe của P3.11 làm đối số cuối. Các bản trước P3.12 chưa hỗ trợ lệnh hydraulic.

## Kiểm tra ngày 28/12/2026

- 361 tư thế chỉnh tay, 361 mốc phát ở 60 Hz. Kiểm tra hướng, độ lồng, tâm chốt, cặp ống song song, chuyển động ngoài mặt phẳng và scale không đều. Sai số lớn nhất dưới 0,26 µm.
- 9 tư thế × 31 mesh so với GLB tĩnh P3.10 và clip mới. Sai số dưới 0,48 µm. Haul và Blink trùng từng byte với P3.11.
- Chromium 1050 × 650 và 390 × 830. Thử thanh trượt, chạy, tạm dừng và đặt lại. Demo dùng GLB tĩnh nhúng sẵn, không cần mạng.
- Bộ core so với P3.11 khớp 80/80 PNG. Trung vị Atelier tăng 0,54%, Grove tăng 7,58%. Hai lượt riêng trên Grove cho +7,42% và −2,19%. Cần đo lại trên CPU ổn định trước khi kết luận.

## Gầu máy xúc · 29/12/2026

Cụm CURL gắn trên STICK, ty CURL_ROD nối trực tiếp tới tai CURL_FORK của BUCKET. Thân và ty được điều khiển bằng hydraulic. Hai chốt nằm trên trục Y ở tư thế nghỉ. Dùng cơ cấu chốt trực tiếp, không mô phỏng liên kết bốn khâu hoặc áp suất dầu.

- Góc gầu từ −45° tới 70° trong Bob, tương ứng −70° tới 45° quanh Z trong GLB.
- Khoảng cách tâm chốt từ 1,714 tới 3,018 m trong phép quét góc. Kiểm tra ty vẫn lồng trong thân ở cả hai đầu hành trình.
- Three.js kiểm tra 361 tư thế và 361 mốc phát clip Dig. Sai số lớn nhất dưới 0,27 µm. Kiểm tra thêm 9 tư thế với 37 mesh, trong đó 31 mesh cũ được đối chiếu với cảnh trước khi thêm xi-lanh gầu.

## Gầu bốn khâu · 30/12/2026

[fourbar.pipe](fourbar.pipe) là biến thể riêng cho chu kỳ Quarry 8,4 giây. Cần phụ giữ hai trục cố định. Gầu, đòn lắc vàng dài 0,86 m và thanh nối xanh dài 0,51 m tạo vòng kín. Bob-Pipe tìm giao điểm hai đường tròn trong mặt phẳng XZ của cần phụ rồi tính góc của hai thanh. Xi-lanh bám vào chốt chung trên đòn lắc. Mô hình nhận góc gầu làm đầu vào, chưa mô phỏng áp suất, lực và va chạm toàn máy.

Để xuất GLB và kiểm tra, dùng thư mục tạm và các gói npm ở mục dựng demo. Đặt BOB thành đường dẫn tuyệt đối tới binary.

```sh
cp tools/atlas/fourbar.mjs tools/atlas/*hydraulic*.mjs bench/atlas/check_fourbar.mjs "$tmp/"
"$BOB" eval --animate Quarry --frames 505 --fps 60 --out "$tmp/Quarry.glb" bench/atlas/fourbar.pipe
node "$tmp/check_fourbar.mjs" "$tmp/Quarry.glb"
node "$tmp/build-hydraulic-demo.mjs" "$tmp/Quarry.glb" "$tmp/Quarry.html"
```

Khi chỉnh góc trong Three.js, gọi bindFourBar(gltf) một lần rồi gọi update() sau khi thay đổi góc BUCKET hoặc cập nhật mixer. Với GLB phát độc lập, sai lệch chốt lớn nhất đo được là 0,125 mm ở các điểm giữa hai mẫu. Kiểm tra thêm 1.351 lần chỉnh góc thủ công, gồm cả kéo quá giới hạn.
