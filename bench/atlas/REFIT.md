# P2.2e · Cập nhật hộp bao khi instance di chuyển

Dùng [cảnh sóng lá](refit_demo.pipe) với bản Bob trên nhánh `perf/atlas-refit`.

```sh
bob eval --frames 120 --render wave.png bench/atlas/refit_demo.pipe
```

Bật cả `inst(..., shared=true)` và `render(frame_cache=true, refit=true)`. Tùy chọn refit mặc định tắt. Chỉ dùng cho nhiều khung trong cùng lệnh.

## Cách hoạt động

- Camera hoặc ánh sáng đổi riêng vẫn dùng lại toàn cây như [P2.2d](FRAME_CACHE.md).
- Nếu hình học các mẫu giữ nguyên, số bản sao không đổi và có thứ tự phân vùng từ khung trước, Bob cập nhật ma trận của từng bản sao ngay cả khi hộp bao giữ nguyên. Bob giữ thứ tự không gian, bảng liên kết duyệt cây và các BVH tam giác.
- Mỗi lượt vẫn tính hộp của mọi instance và quét các nút từ dưới lên. Chỉ ghi lại nút có hộp thay đổi. Nút cha bỏ qua phép hợp nếu cả hai con giữ nguyên. Chưa có danh sách riêng do bộ điều khiển chuyển động cung cấp để bỏ qua hoàn toàn các phần đứng yên.
- Khi hình học mẫu hay số bản sao thay đổi, dựng lại cây cấp cảnh. Các BVH tam giác không đổi ở cùng chỉ số vẫn có thể dùng lại.
- Ước lượng chi phí bằng tổng diện tích hộp các nút chia cho diện tích hộp gốc. Mỗi nút trong có trọng số 1, nút lá có trọng số bằng số bản sao. Nếu kết quả không hữu hạn hoặc vượt 130% mốc lần dựng gần nhất, Bob bỏ kết quả cập nhật và dựng lại trước khi truy vết. So với mốc cố định để phát hiện suy giảm tích lũy. Sau hai lần từ chối liên tiếp, sáu lần chuyển khung đủ điều kiện tiếp theo sẽ dựng trực tiếp rồi mới thử lại. Đây là ngưỡng thử nghiệm, chưa tối ưu cho mọi cảnh.

## Đọc thống kê

| Trường | Ý nghĩa trong toàn lệnh |
|---|---|
| tree_builds | Số lần dựng cây cấp cảnh, kể cả khung đầu |
| refits | Số lượt chấp nhận cập nhật |
| nodes_updated | Tổng số hộp nút đổi trong các lượt được chấp nhận |
| quality_rebuilds | Số lần thử cập nhật rồi dựng lại vì chi phí |
| refit_skips | Số lần bỏ qua thử cập nhật trong khoảng nghỉ |

Chỉ số bvh và trace trong CLI là thời gian của **khung cuối**. Thời gian toàn lệnh bao gồm mọi khung, đọc script, ghi ảnh và chương trình đo. Các bề mặt trùng khít ở cùng khoảng cách cần kiểm tra riêng vì thứ tự duyệt có thể khác.

## Tái lập

Linux x86-64, 9 luồng, Rattle `-O3 --whole-program --unproved`. P2.2d là [commit đối chứng](https://github.com/hungtvb/bob/commit/2cb1c23cd4800e677e8d05009ff7840ec3047e64). Hai bản cùng bật chia sẻ và cache. Chỉ bản mới bật refit. Chạy từ gốc repo, dùng compiler C và thư mục đầu ra mới.

```sh
python bench/atlas/refit.py /path/to/p22d /path/to/p22e /tmp/pairs
python bench/atlas/refit.py /path/to/p22d /path/to/p22e /tmp/motion --motion
python bench/atlas/refit.py /path/to/p22d /path/to/p22e /tmp/large --large
python bench/atlas/check_refit.py /path/to/p22d /path/to/p22e
python bench/atlas/core.py /path/to/p22d /path/to/p22e /tmp/control --runs 20
```

## Số đo

Chuỗi 4 khung, 96 × 96, 2 mẫu. Trung vị 20 cặp sau một cặp làm nóng, thứ tự chạy đảo luân phiên. So SHA-256 từng PNG sau khi dừng đồng hồ. Bốn hàng đầu có 1.024 lá. Drift tịnh tiến toàn bộ, sparse di chuyển 32 lá, rotate xoay từng lá, shuffle đảo mạnh vị trí giữa các khung. Hàng cuối tịnh tiến 19.008 lá. [Số liệu](refit_results.json).

| Cảnh | Toàn lệnh (ms) | Chênh lệch | BVH cuối (ms) | Truy vết cuối (ms) | RSS đỉnh (MiB) |
|---|---:|---:|---:|---:|---:|
| drift | 86.52 → 86.24 | -0.32% | 0.30 → 0.00 | 4.30 → 4.40 | 5.85 → 6.04 |
| sparse | 84.55 → 84.07 | -0.57% | 0.30 → 0.00 | 4.35 → 4.30 | 5.93 → 6.03 |
| rotate | 88.41 → 88.41 | +0.00% | 0.70 → 0.40 | 4.40 → 4.50 | 6.11 → 6.36 |
| shuffle | 87.54 → 88.65 | +1.27% | 0.50 → 0.50 | 4.80 → 4.90 | 5.85 → 6.04 |
| drift 19.008 | 765.64 → 731.83 | -4.42% | 6.40 → 0.80 | 4.55 → 4.60 | 32.80 → 33.09 |

Giá trị 0,00 ms ở cột BVH là kết quả làm tròn từ đồng hồ CLI có độ phân giải hiển thị 0,1 ms. Ở cảnh nhỏ, tiết kiệm khi cập nhật cây không đem lại cải thiện đáng kể cho toàn lệnh. Với 19.008 lá, thời gian BVH ở khung cuối giảm 87,5%, toàn lệnh giảm 4,42%. Cả năm trường hợp tăng nhẹ RSS đỉnh. Giữ mặc định tắt.

## Kiểm tra chuỗi dài

Bốn chuỗi 120 khung, 1.024 lá, mỗi chuỗi một cặp lệnh. 480/480 cặp PNG khớp từng byte. Thời gian toàn lệnh thay đổi từ giảm 7,59% đến tăng 3,56% trong lần chạy này. Chưa đủ lượt để kết luận tốc độ trung vị trên chuỗi dài.

- Drift, sparse và rotate đều dựng cây một lần rồi chấp nhận 119 lần cập nhật. Với sparse, tổng số lần ghi hộp nút là 18.921, so với 60.809 khi dịch toàn cảnh.
- Shuffle dựng cây ở cả 120 khung, trong đó có 30 lần từ chối vì chất lượng và 89 lần bỏ qua thử cập nhật. Bản thử đầu không có thời gian nghỉ phải từ chối 119 lần.
- Hai bài bổ sung mỗi bài 12 khung kiểm tra khả năng trở lại chế độ cập nhật sau thời gian nghỉ và cảnh hai nhóm xoay riêng. 24/24 cặp PNG khớp.
- Thử đổi số lượng, đổi hình học, chỉ đổi camera, đổi tỉ lệ riêng trong bốn ca ngắn. Cả ảnh và bộ đếm đều đạt. Bài đo 20 cặp cho mỗi cấu hình ở bảng trên khớp 400/400 khung, không tính làm nóng.

## Hồi quy

Tắt refit, 80/80 cặp ảnh đối chứng khớp. Thời gian toàn lệnh của Atelier tăng 1,97%, Grove giảm 1,06%, Bicycle tăng 2,48%, Emissive Lights giảm 2,41%. Cả bốn dưới ngưỡng tăng 5%. Bài frame_cache.py chạy với --runs 0, check_shared, check_lazy, 35 kiểm thử Python, check_smooth_add và test_native_input đạt. Chưa xác minh CI và GPU.
