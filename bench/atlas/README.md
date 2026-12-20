# Bob X · P0.1

Nhánh thử nghiệm trên Bob 0.1.8 Linux x86-64, commit nền c58db66. Công cụ Python chỉ tham gia khi được gọi trực tiếp. Không thay định dạng Bob-Pipe, mã renderer hoặc binary phân phối.

## Xuất GLB cho một mẫu lặp theo vị trí

Từ thư mục gốc, với Python 3.9+ và binary Bob trong dist hoặc đường dẫn truyền qua --bob.

```sh
printf '[[0,0,0],[1,2,3],[2,0,1]]' > /tmp/xyz.json
python3 tools/atlas/instances.py bench/atlas/leaf.pipe /tmp/xyz.json /tmp/leaves.glb --name leaf
python3 bench/check_glb.py /tmp/leaves.glb
```

Bob dựng duy nhất một mẫu. Công cụ giữ nguyên dữ liệu nhị phân và tạo một node cho mỗi tọa độ XYZ theo mét, đổi từ Z-up sang Y-up. Camera phải được đặt cho toàn cảnh. Cần cung cấp file mẫu một mesh tĩnh và danh sách tọa độ riêng. Chưa tự chuyển cảnh inst bất kỳ, chưa hỗ trợ xoay, scale, sửa riêng từng mesh hay dùng trong path tracer.

## Cách đo lại

```sh
python3 -m unittest bench.atlas.test_instances
python3 bench/atlas/export.py > /tmp/export.json
python3 bench/atlas/measure.py > /tmp/preview.json
# Khi có binary mới
python3 bench/atlas/measure.py --candidate bazel-bin/bob > /tmp/paired.json
```

Một lượt làm nóng rồi 20 lượt đo cho mỗi trường hợp, xen kẽ thứ tự hai bản. Mỗi lệnh chạy trong tiến trình mới. Thời gian thực gồm khởi động và ghi file, dừng trước khi tính SHA256. RSS lấy từ wait4 trên Linux, là mức đỉnh của tiến trình lớn nhất, không phải tổng RAM đồng thời của Python và Bob. p0.json lưu số đo rút gọn. Kết quả phụ thuộc máy và tải nền.

| Xuất 1.024 lá | Bob --scene | Công cụ dùng chung mesh |
|---|---:|---:|
| Số mesh | 1.024 | 1 |
| Số node kể cả camera | 1.025 | 1.025 |
| Byte | 23.507.492 | 91.668 |
| Trung vị thời gian (ms) | 102,44 | 40,61 |
| Trung vị RSS (KiB) | 74.960 | 15.232 |

Hai file qua bench/check_glb.py. So sánh tên, camera, vật liệu, chỉ số tam giác, pháp tuyến và vị trí đỉnh trong không gian thế giới. Sai số vị trí tối đa theo trục là 0,000000237 m sau khi làm tròn lên. Cảnh tổng hợp dùng ellipsoid, chưa đại diện cho lá có UV hay độ trong.

## Mốc render CPU 9 luồng, 8 mẫu mỗi pixel

| Cảnh | Tổng ms | BVH ms | Trace ms | RSS KiB |
|---|---:|---:|---:|---:|
| Grove | 589,38 | 265,4 | 206,85 | 101.950 |
| Bicycle | 716,84 | 30,8 | 370,75 | 40.560 |
| Emissive lights | 451,73 | 6,15 | 344,75 | 21.040 |

Mỗi cảnh cho cùng SHA256 PNG qua 20 lần. Đã chạy binary gốc trên 32 task, kiểm tra 107 case qua fuzz.check_file với đối chiếu Sculta tắt, 52 kiểm tra MCP đều qua. Chưa chạy bộ so sánh đầy đủ với Sculta.

## Phần còn lại

Bazel 9.3.1 dừng khi xác thực TLS với bcr.bazel.build. Checkout anthropics/rattle 3237c1496bb7566637d2bacf51c67d8c984d4e56 chưa có build/rattle. Môi trường 9,7 GiB thiếu rustup và dưới cấu hình 32 GiB trong hướng dẫn bootstrap. Cần máy build đáp ứng yêu cầu và kho phụ thuộc có chứng chỉ tin cậy để biên dịch //:bob và kiểm tra //:bob_proved.

Bước kế tiếp là giữ mesh và ma trận trong src/lang.rt, BVH hai cấp trong src/render.rt và so sánh PNG, thời gian, RSS trên cùng máy. Mục tiêu giảm 30% thời gian preview và 40% RAM render vẫn chưa được kiểm chứng. Xem [kế hoạch](../../docs/Bob-X-Plan.md).
