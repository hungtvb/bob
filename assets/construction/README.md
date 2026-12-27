# Công trường · Bộ 3D cho video giải thích

Tám GLB độc lập và một tải đá tùy chọn. Tất cả dùng mét, Y lên, +X tiến, Z ngang và nền Y = 0. Trái là −Z khi ngồi trong xe nhìn về +X. Mỗi GLB tự chứa hình học, màu đỉnh, vật liệu PBR và các clip tương ứng. Không cần texture, bộ giải nén hoặc kết nối mạng để đọc GLB. Kính xanh xám dùng vật liệu đục có phản chiếu để dễ nhìn ở cỡ nhỏ.

| Tệp | Tam giác | Kích thước hoặc chiều cao | Góc xem |
|---|---:|---|---|
| [excavator.glb](glb/excavator.glb) | 17.108 | Thân khoảng 4,4 m, cabin 3,12 m, hai cần 4,8 và 2,6 m | [Trước](previews/excavator-front.jpg) · [Chéo](previews/excavator-angle.jpg) · [Sau](previews/excavator-rear.jpg) · [Múc](previews/excavator-action.jpg) |
| [roller.glb](glb/roller.glb) | 12.652 | 5,02 × 2,46 × 3,00 m cả nắp trục và đèn, trống 1,50 × 2 m | [Trước](previews/roller-front.jpg) · [Chéo](previews/roller-angle.jpg) · [Sau](previews/roller-rear.jpg) |
| [dump-truck.glb](glb/dump-truck.glb) | 24.948 | 7,73 × 2,81 × 3,22 m tính cả gương, thùng rộng khoảng 2,5 m | [Trước](previews/dump-truck-front.jpg) · [Chéo](previews/dump-truck-angle.jpg) · [Sau](previews/dump-truck-rear.jpg) · [Đổ](previews/dump-truck-action.jpg) |
| [grout-drill.glb](glb/grout-drill.glb) | 13.296 | 4,26 × 2,53 × 7,20 m | [Trước](previews/grout-drill-front.jpg) · [Chéo](previews/grout-drill-angle.jpg) · [Sau](previews/grout-drill-rear.jpg) |
| [forest-tall.glb](glb/forest-tall.glb) | 2.376 | 7,60 m | [Trước](previews/forest-tall-front.jpg) · [Chéo](previews/forest-tall-angle.jpg) · [Sau](previews/forest-tall-rear.jpg) |
| [forest-layered.glb](glb/forest-layered.glb) | 2.676 | 5,25 m | [Trước](previews/forest-layered-front.jpg) · [Chéo](previews/forest-layered-angle.jpg) · [Sau](previews/forest-layered-rear.jpg) |
| [forest-slender.glb](glb/forest-slender.glb) | 2.244 | 6,75 m | [Trước](previews/forest-slender-front.jpg) · [Chéo](previews/forest-slender-angle.jpg) · [Sau](previews/forest-slender-rear.jpg) |
| [forest-shrub.glb](glb/forest-shrub.glb) | 1.776 | 1,16 m | [Trước](previews/forest-shrub-front.jpg) · [Chéo](previews/forest-shrub-angle.jpg) · [Sau](previews/forest-shrub-rear.jpg) |

Kích thước xe ghi theo dài × rộng × cao. [qa.json](qa.json) lưu các trục theo thứ tự X, Y, Z. Máy xúc dài 9,03 m và cao 4,35 m nếu tính cả cần ở tư thế mặc định.

## Dùng trong Three.js

- Máy xúc có EXCAVATOR_ROOT, TRACK_BASE với TRACK_L và TRACK_R, UPPER_BODY quay Y. Chuỗi BOOM → STICK → BUCKET quay Z tại chốt. Clip Dig_Lift_Dump dài 6 giây. Từng xi-lanh và piston quay tại đầu chốt, trục dọc +X hướng về đầu kia. Nếu đổi góc ngoài clip, dùng userData.target để cập nhật hướng theo chốt đối diện trong không gian của node cha. Kiểm tra hành trình khi đổi tư thế.
- Máy lu có CHASSIS, REAR_FRAME và FRONT_FRAME. Clip Steer bẻ khớp theo Y. FRONT_DRUM và REAR_WHEEL_L/R xoay Z. Trên cả máy lu và xe ben, Roll_4m quay bánh tại chỗ cho 4 m đường trong 2 giây. Dịch root +4 m đồng bộ trong cảnh hoặc điều khiển trực tiếp bằng wheel.rotation.z -= distance / wheel.userData.radius. Chọn một cách. Moay-ơ chuyển động cùng bánh.
- Xe ben có CHASSIS, CAB, WHEEL_FL/FR/ML/MR/RL/RR và BED_HINGE → DUMP_BED → REAR_GATE. Clip Tip_Return dài 6 giây nâng 40°, mở cửa, thu HYDRAULIC_CYLINDER và HYDRAULIC_ROD. Đặt [stone-load.glb](loads/stone-load.glb) vào cùng gốc tọa độ với xe và chạy Unload_6s cùng thời điểm. Để giữ đá ở cuối, dùng LoopOnce và clampWhenFinished cho cả hai clip. Có thể tách tải đá khỏi xe sau khi dừng để xe đi tiếp.
- Giàn khoan có BASE, GROUT_PUMP và DRILL_MAST → LIFT_CARRIAGE → DRILL_HEAD → DRILL_ROD. Drill_Feed dài 6 giây, đầu xoay quanh Y, cụm trượt hạ 1,685 m rồi trở lên. Đầu mũi dừng sát nền. Hạ thêm nếu cảnh đã có lỗ khoan.
- Cây dùng một mesh và một vật liệu mỗi mẫu. [instance-forest.mjs](instance-forest.mjs) tạo InstancedMesh từ GLB đã tải và mảng Matrix4. Chia theo vùng để loại cây ngoài khung hình. Đã thử tạo 250 bản sao mỗi loại, chưa đo FPS trên thiết bị đích.

## Xem và dựng lại

Chạy từ thư mục này với Node và npm. Các tệp GLB xuất sẵn dùng trực tiếp được. Mã dựng và trình xem dùng Three.js, không phụ thuộc Blender hoặc bản native Bob.

```sh
npm ci
npm run build
npm test
python -m http.server 8080 --bind 127.0.0.1
```

Mở [viewer.html](http://127.0.0.1:8080/viewer.html), chọn model và chuyển động, kéo để xoay hoặc cuộn để phóng. Chạy python render.py với Playwright và Chromium để xuất lại ảnh. Biến CHROMIUM cho phép chọn đường dẫn trình duyệt.

## Phạm vi kiểm thử

Kiểm tra glTF Validator và GLTFLoader, vật liệu, gốc Y, hướng quay và hành trình. Clip được kiểm tra ở 48 thời điểm mỗi giây. Dò giao tam giác ở 24 thời điểm mỗi giây trên 47 cặp bộ phận nêu trong qa.json cùng cặp cửa và đá. Các tiếp xúc lắp ghép như trục với moay-ơ hoặc chốt với vỏ không được coi là va chạm. Kiểm tra theo mẫu chưa đảm bảo mọi tư thế tùy chỉnh đều không giao nhau.

Đây là tài sản minh họa. Chuyển động thủy lực và 35 viên đá dùng hoạt ảnh đã dựng sẵn. Không có mô phỏng vật lý đất, dòng vữa, va chạm giữa các viên đá hoặc chuyển động riêng của từng mắt xích. Đặt nền đất và lớp vật liệu riêng trong cảnh của video.

Sau khi cài phụ thuộc, chạy `node offline.mjs` để tạo Construction-Viewer.html có thể mở trực tiếp trong trình duyệt có WebGL2.
