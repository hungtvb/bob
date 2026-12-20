# Atlas Studio · Máy ảnh Atlas 35

Bộ tạo hình viết bằng Python 3, xuất mã Bob-Pipe chạy trên Bob 0.1.8. Thân máy, nút, vòng ống kính và vật liệu được tạo bằng Bob. Blender chỉ dùng để đối chiếu. Chạy lệnh từ thư mục gốc của repo.

## Dựng nhanh

```sh
python3 tools/atlas/product.py --output out/atlas
python3 bench/check_glb.py out/atlas/Atlas35-Model.glb
python3 tools/atlas/product.py --output out/atlas --final
```

Lệnh đầu tạo Preview.png, Atlas35.pipe và Atlas35-Model.glb. Thêm --final để lấy Bob.png ở 1296 × 900, 24 mẫu/pixel. Thêm --bob PATH nếu dùng bản Bob khác. File GLB dành cho nhập vào phần mềm 3D có 225 mesh dưới một node gốc đổi đơn vị từ cm sang m. Thân máy rộng 13,8 cm. Hai tấm phản chiếu chỉ nằm trong cảnh studio. Màu và độ nhám cơ bản đi theo GLB, shader thủ tục cần dựng lại khi chuyển renderer.

## Đối chiếu Cycles

```sh
dist/bob-linux-x86_64 eval --scene --out out/atlas/Atlas35.glb out/atlas/Atlas35.pipe
(cd out/atlas && blender -b -t 9 -P ../../tools/atlas/compare_cycles.py)
```

Dùng file cảnh có camera để giữ nguyên góc máy. Script đổi đèn spot do GLB xuất ra thành đèn diện tích, đặt lại sàn và dựng gần đúng vân da. Hai bản cùng số mẫu và độ phân giải, Bob bật denoise còn Cycles tắt vì bản Blender 4.3.2 thử nghiệm thiếu OpenImageDenoise. Thời gian Cycles chỉ tính render, lệnh Bob tính cả dựng cảnh. Dùng cặp ảnh để đánh giá độ sáng mép, chi tiết vòng xoay và phản chiếu. Không suy ra tốc độ tương đối của hai engine từ cặp này.

## Tái sử dụng và đo

Studio.drum trong studio.py tạo hình trụ hoặc ống từ tiết diện xoay, với bán kính bo và số rãnh tùy chọn. Chỉ bo vành cần thiết. Dùng lathe=False để so với bevel(all) trên hình trụ và ống. Chọn --plain khi chạy rangefinder.py để xem bản ít chi tiết, --asset để bỏ studio, --bevel cho đối chứng đầy đủ chi tiết.

```sh
python3 tools/atlas/bench_studio.py
```

Script so tên, kiểm tra trạng thái kín và sai khác hộp bao mà Bob in ra. Kiểm tra này không chứng minh hai lưới giống nhau từng đỉnh. Mỗi phương pháp có một lượt làm nóng và năm lượt đo xen kẽ, tiến trình mới mỗi lượt. Build đo bob eval từ file .pipe đã sinh. Preview gồm cả dựng hình, render và ghi PNG. Mốc đo chỉ áp dụng cho Atlas 35 trên CPU 9 luồng.

| Trung vị | Bo toàn bộ | Tiết diện xoay |
|---|---:|---:|
| Dựng hình | 1,0497 s | 0,0833 s |
| Preview 400 × 277 | 2,1002 s | 0,8822 s |
| Tam giác cảnh | 228.160 | 111.832 |

Dữ liệu từng lượt theo giây

```text
Max difference in printed bounds: 0.010000000000000231
build {'bevel': [1.0083, 1.0191, 1.0497, 1.1078, 1.232], 'lathe': [0.0928, 0.0833, 0.0741, 0.0952, 0.0751]} {'bevel': 1.0497, 'lathe': 0.0833}
preview {'bevel': [2.2011, 2.0266, 2.1002, 2.2831, 2.0327], 'lathe': [0.901, 0.8285, 0.8822, 1.0364, 0.88]} {'bevel': 2.1002, 'lathe': 0.8822}
```
