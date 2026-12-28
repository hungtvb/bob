# P2.2d · Dùng lại BVH trong một lệnh render nhiều khung

Bật bằng `render(frame_cache=true)` trong Bob-Pipe. Mặc định tắt. [Cảnh thử](cache_demo.pipe) có 1.024 lá và camera quay một vòng.

```sh
bob eval --frames 120 --render orbit.png bench/atlas/cache_demo.pipe
```

Sau khung đầu, camera, ánh sáng, màu và cường độ phát sáng có thể thay đổi mà không buộc dựng lại BVH. Bob vẫn chạy script mỗi khung, cập nhật vật liệu, bảng lấy mẫu nguồn sáng, đèn, camera và ảnh môi trường. Không tái sử dụng pixel.

- `cache_hits` đếm số khung dùng lại toàn bộ cấu trúc tăng tốc.
- `tree_builds` đếm các khung dựng cây toàn cảnh, gồm cả lần đầu.
- `mesh_reuses` đếm cây tam giác của từng mẫu được giữ khi phải dựng lại cây cấp cảnh. Không cộng các khung đã trúng toàn bộ cache.

Bộ đếm cộng dồn trong lệnh. Các trường bvh, trace và denoise vẫn là số liệu riêng khung cuối. Gọi từng lệnh một khung không có lợi từ cache.

## Khi nào phải dựng lại

Bob chỉ giữ cấu trúc của khung trước. So sánh chính xác tọa độ đỉnh, thứ tự mặt, chỉ số, góc làm mịn và bán kính bo cạnh. Đối với instance, kiểm tra thêm thứ tự mẫu, ma trận, vị trí và dữ liệu dùng tính hộp bao. Các khóa lưu bit đầy đủ, không dùng địa chỉ bộ nhớ hay mã băm rút gọn.

Khi dùng `shared=true`, thay đổi vị trí hoặc xoay giữ được cây tam giác của mẫu, nhưng vẫn dựng lại toàn bộ cây cấp cảnh. Mẫu đổi hình học chỉ được dùng lại khi khóa tại cùng vị trí trong danh sách khớp. Đối với cảnh thường, thay đổi hình học dựng lại toàn bộ BVH. Chưa cập nhật riêng từng nhánh cây. Lưu và so sánh các khóa tốn RAM và CPU.

## Phép đo

Linux x86-64, Rattle `-O3 --whole-program --unproved`, 9 luồng, đối chứng [P2.2c](https://github.com/hungtvb/bob/commit/a7dd282563182425b72cada37d6101b8498bf9ec). So SHA-256 từng PNG và kiểm tra bộ đếm. Mỗi lệnh gồm 4 khung 96 × 96, 2 mẫu mỗi pixel. Sáu kiểu lá, 192 bản sao. Một cặp làm nóng, 20 cặp chạy luân phiên. Đồng hồ đo toàn lệnh gồm đọc script và ghi ảnh. RSS đỉnh của Bob lấy qua [rss.c](rss.c). [Dữ liệu](frame_pairs.json).

| Cảnh | P2.2c → P2.2d (ms) | RSS đỉnh (KiB) | Số lần dựng cây cảnh | Số cây mẫu dùng lại khi dựng |
|---|---:|---:|---:|---:|
| Camera, không chia sẻ mesh | 233,94 → 116,95 | 25.044 → 25.606 | 1 | 0 |
| Camera, chia sẻ mesh | 63,17 → 57,91 | 4.936 → 5.488 | 1 | 0 |
| Xoay từng lá | 65,34 → 61,19 | 4.862 → 5.410 | 4 | 18 |
| Thay một trong sáu mẫu | 61,91 → 61,94 | 4.920 → 5.592 | 4 | 15 |

Hai dòng đầu thay đổi cách lưu hình học nên chỉ so sánh tốc độ trong cùng hàng. Cả bốn cấu hình đều tăng RAM. Đổi một mẫu mỗi khung gần như không cải thiện thời gian. Bảy ca ngắn bổ sung kiểm tra tịnh tiến, đổi màu, topology, bo cạnh, góc làm mịn, đèn và phát sáng. Chỉ kiểm tra tính đúng ở bảy ca này.

## Tái lập

Chạy từ gốc repo với các thư mục đầu ra mới, compiler C và phụ thuộc của core.py.

```sh
python bench/atlas/frame_cache.py /path/to/p22c /path/to/p22d /tmp/pairs
python bench/atlas/frame_cache.py /path/to/p22c /path/to/p22d /tmp/motion --motion
python bench/atlas/core.py /path/to/p22c /path/to/p22d /tmp/control --runs 20
```

## Chuỗi 120 khung và hồi quy

[Mỗi cấu hình chạy một cặp lệnh dài](frame_motion.json), chưa có trung vị cho chuỗi dài. Cả 480 cặp PNG khớp từng byte.

| Cấu hình | Thời gian (giây) | Trúng toàn bộ | Cây mẫu tái sử dụng |
|---|---:|---:|---:|
| Camera, không chia sẻ mesh | 6,703 → 1,830 | 119 | 0 |
| Camera, chia sẻ mesh | 1,677 → 1,521 | 119 | 0 |
| Xoay lá | 1,662 → 1,516 | 0 | 714 |
| Đổi hình một mẫu | 1,912 → 1,860 | 0 | 595 |

Ở hai hàng cuối, camera cũng di chuyển. Khi xoay, 6 × 119 cây mẫu được giữ. Khi đổi hình một mẫu, 5 × 119 cây mẫu được giữ. Các phép đo dùng ảnh nhỏ để thấy chi phí dựng cây. Chưa kết luận tốc độ video độ phân giải sản xuất.

Tắt cache, 80/80 cặp đối chứng khớp. Thời gian toàn lệnh Meridian giảm 1,24%, Grove giảm 1,94%, Bicycle giảm 0,72%, Emissive Lights tăng 3,10%. Đạt 35 kiểm thử Python, check_shared, check_lazy, check_smooth_add và test_native_input. Chưa kiểm tra CI hoặc GPU.
