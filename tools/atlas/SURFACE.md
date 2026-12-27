# Bob X P1.3 · Vân bề mặt · 27/12/2026

Bản Linux x86-64, Rattle `-O3 --whole-program`, chế độ unproved. Bản đối chứng P1.2 dùng cây nguồn của 7a9daf3. Các shader chỉ áp dụng trong renderer Bob. Không thêm tam giác. Chưa đưa hiệu ứng sang GLB.

| Shader | Mẫu Meridian 04 | Cách tạo |
|---|---|---|
| `milled` | Vành mặt số, scale 24, bump 0,65 | Vòng đồng tâm trong mặt XY quanh tâm chi tiết |
| `scratches` | Vàng hồng, scale 46, bump 0,58 | Nhiễu kéo dài theo brush_angle trong mặt XY |
| `hide` | Dây da, scale 33, bump 1,1 | Hai lớp nhiễu lệch trục tạo rãnh, thêm hạt nhỏ khi nhìn gần |

Scale là tần số trong đơn vị cảnh. Bump điều khiển độ nghiêng pháp tuyến. Đặt bump bằng 0 vẫn giữ biến thiên màu và độ nhám. Đặt scale bằng 0 để trả lại vật liệu nền. Hướng XY chưa bám theo UV hoặc chi tiết xoay. Bản đầu của dây da còn lộ ô vuông ở cận cảnh, bản sau đã trộn thêm một lưới xoay và tăng mật độ hạt.

## Đối chứng chuyển động

Lấy kích thước vùng chiếu của pixel nhân với tần số và hiệu chỉnh theo góc nhìn. Độ tương phản, độ nhám bổ sung và độ nghiêng pháp tuyến giảm dần từ 0,15 đến 0,5 chu kỳ mỗi pixel. Bỏ qua tính vân khi vượt ngưỡng. Cách này có thể làm mất vân ở góc xiên.

Dùng ba tấm mẫu phẳng, scale 40, cùng đèn và 128 × 128, 6 mẫu, tắt khử nhiễu. Camera cách tâm 1,15 hoặc 4,5 đơn vị, nghiêng từ 22° đến 25° theo bước 0,5°. Mỗi khung có một bản tắt hiệu ứng. Kiểm tra 42 cặp ảnh và 3 cặp scale bằng 0.

| Bề mặt | Chênh lệch trung bình giữa các khung gần | Cao nhất trong 6 bước | Xa |
|---|---:|---:|---:|
| Vân phay | 2,82 | 2,95 | 0 |
| Vết xước | 1,76 | 1,84 | 0 |
| Da | 0,39 | 0,40 | 0 |

Mỗi khung lấy RGB bật trừ RGB tắt. Giữa hai khung liên tiếp, lấy trị tuyệt đối của thay đổi phần chênh đó, trung bình trên mọi pixel và kênh màu (thang 255). Chỉ số này gồm cả chuyển động của hoa văn và nhiễu lấy mẫu. 21 cặp ở xa trùng hoàn toàn. Thử thêm 13 khoảng cách từ 1,1 tới 3,5, bước 0,2 ở góc 22°. Chênh lệch RGB tuyệt đối trung bình so với bản tắt giảm đều từ 17,85 (phay), 13,48 (xước) và 3,41 (da) về 0 ở khoảng cách 3,1. Chưa thử chuyển động nhanh. Chưa kết luận hết nhấp nháy cho mọi cảnh.

## Tái lập

Cần Python với NumPy và Pillow cho bộ kiểm tra. Chọn thư mục kết quả chưa tồn tại.

```sh
python tools/atlas/check_surface.py /path/to/p12 /path/to/p13 /tmp/surface
python tools/atlas/calibre.py --view strap --surface > strap.pipe
/path/to/p13 eval --render strap.png strap.pipe
```

Chọn `--view hero` để xem toàn cảnh. Kiểm thử Python 32/32, native input và smooth_add đều đạt.

## Thời gian đối chứng

Cảnh P1.2 với `--brushed`, tắt ba shader mới. Đo từ lúc gọi lệnh đến lúc ghi xong PNG, 160 × 160, 2 mẫu, 20 lượt mỗi bản mỗi góc, đảo thứ tự từng cặp. Hai ảnh PNG trùng từng byte với P1.2.

| Góc | Trung vị P1.2 | Trung vị P1.3 | Chênh lệch |
|---|---:|---:|---:|
| Hero | 894,28 ms | 873,93 ms | −2,28% |
| Macro | 996,28 ms | 885,73 ms | −11,10% |

Không vượt ngưỡng tăng 5% trong lần đo này. Chưa đo RAM đỉnh, chưa so tốc độ khi bật hiệu ứng hoặc ở độ phân giải cuối. Hai ảnh 1080 × 1080, 14 mẫu, 65.888 tam giác dùng để xem chất lượng. Thời gian trên máy dùng chung có thể dao động.
