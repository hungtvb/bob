# P2.2 · Dùng chung hình học trong renderer CPU

Bật thử nghiệm theo lệnh `inst`. Mặc định vẫn dùng từng bản sao độc lập. Chạy trên Bob biên dịch từ nhánh `perf/atlas-instances`.

```text
_leaf = sphere(0.1,12) | scale(1,0.45,0.1) | mat(color=(0.14,0.42,0.06))
inst(_leaf,shared=true,at=[(i%32*0.22,i//32*0.13,0.15) for i in range(1024)])
camera((3.4,-5,8),(3.4,2,0),fov=46)
```

Dòng thống kê `tris=264` và `instances=1024` cho biết renderer lưu 264 tam giác cho cả dãy. Thiếu trường `instances` nghĩa là đang dùng đường cũ.

## Phạm vi

- Một nhóm độc lập, dùng tên mẫu bắt đầu bằng dấu gạch dưới. Có thể dùng camera, nền và đèn. Phép xoay và tỉ lệ phải giống nhau trong nhóm. Tỉ lệ được phép khác theo từng trục.
- Bob dựng cây BVH tam giác cho bản đầu tiên sau biến đổi. Cây cấp cảnh dùng cùng hàm chia hộp bao theo diện tích bề mặt, với liên kết tới nút tiếp theo khi bỏ qua một nhánh. Tia được tịnh tiến về tọa độ của bản đầu tiên. Pháp tuyến, khoảng cách và hướng tia không cần đổi. Tia bóng có thể dừng ngay khi chạm một bản sao đục.
- Khi có thêm part, thay thế, xóa, lọc bớt part, dùng biến đổi riêng, kính, vật liệu phát sáng hoặc shader thủ tục, Bob dùng đường cũ. Tùy chọn này không gom nhiều nhóm khác nhau.
- Trình đọc cảnh vẫn tạo các mesh có tên riêng để giữ hành vi sửa và xuất. Dùng chung chỉ bắt đầu khi dựng hình để render. RAM đầu vào vẫn tăng theo số bản sao. Chưa có cache qua các khung hình. Độ chính xác hữu hạn của phép trừ tọa độ có thể ảnh hưởng điểm sát cạnh ở cảnh có độ lệch tọa độ rất lớn.

## Tái lập

Linux x86-64, 9 luồng, Rattle `-O3 --whole-program --unproved`, đối chứng P2.1 `c24265b`. Chạy từ gốc repo, dùng hai thư mục đầu ra mới.

```sh
python bench/atlas/check_shared.py /path/to/p21 /path/to/p22
python bench/atlas/shared.py /path/to/p21 /path/to/p22 /tmp/shared --runs 20
python bench/atlas/core.py /path/to/p21 /path/to/p22 /tmp/control --runs 20
```

20 cặp mỗi cảnh sau một cặp làm nóng, đảo thứ tự mỗi lượt. So SHA-256 sau khi dừng đồng hồ. Kích thước 128 × 128, 3 mẫu, phù hợp đo thời gian chuẩn bị. Không suy rộng sang video hay ảnh độ phân giải cao. Cảnh Grove dùng lá mô phỏng bằng cầu dẹt, camera được lùi ra khi tăng từ 32 × 32 lên 64 × 64 lá.

## Kiểm tra

- 10 ca so ảnh 96 × 96 gồm tịnh tiến, xoay kèm scale lệch, chồng lấn, scale riêng, xoay riêng, thay part, xóa part, thêm vật thể, kính và phát sáng. Ba ca đầu dùng chung, bảy ca sau tự chuyển về đường cũ. Kiểm tra cả số tam giác và số bản sao.
- Hai lệnh `eval --scene --out` xuất toàn bộ 1.024 lá thành GLB khớp từng byte giữa hai bản, SHA-256 `a627ade6f2791d42fc11d86a91d35787ca3aac1cbc8039d92aaa539bf736f25e`. GLB vẫn chứa các bản sao đầy đủ.

## Kết quả CPU

Hai hàng đầu bật chia sẻ trên P2.2. Bốn hàng sau giữ nguyên script cũ để kiểm tra hồi quy. [Số liệu từng lượt](shared.json).

| Cảnh | Toàn lệnh (ms) | Thay đổi | RSS đỉnh (MiB) | Thay đổi | Hình học và BVH (ms) | Truy vết (ms) |
|---|---:|---:|---:|---:|---:|---:|
| grove-1024 | 292.15 → 63.66 | -78.21% | 82.07 → 19.62 | -76.09% | 220.80 → 0.40 | 15.50 → 13.60 |
| grove-4096 | 1173.73 → 193.97 | -83.47% | 297.99 → 47.54 | -84.05% | 958.10 → 1.20 | 20.90 → 11.90 |
| atelier | 1036.98 → 1016.92 | -1.93% | 79.37 → 79.49 | +0.16% | 210.10 → 203.80 | 123.55 → 122.30 |
| grove | 286.99 → 289.17 | +0.76% | 82.05 → 82.28 | +0.28% | 213.05 → 215.25 | 16.95 → 16.35 |
| bicycle | 273.56 → 276.76 | +1.17% | 23.58 → 23.70 | +0.53% | 24.10 → 25.25 | 28.15 → 27.05 |
| emissive_lights | 71.55 → 71.62 | +0.10% | 14.75 → 14.75 | +0.00% | 5.50 → 5.50 | 24.70 → 24.95 |

120/120 cặp PNG trùng khớp. Mức tăng thời gian lớn nhất ở cảnh đối chứng là 1,17%, dưới ngưỡng 5%. Hai mật độ Grove đều đạt mục tiêu giảm 30% tổng thời gian và 40% RAM. Lợi ích tập trung vào bước chuẩn bị hình học và BVH. Chưa kiểm tra GPU, CI hay camera chạy 120 khung.

Thử thêm 19.008 lá, lưới 144 × 132, camera `camera((15.8,-23,36),(15.8,8.5,0),fov=46)`. Một cặp sau khi làm nóng khớp PNG. Thời gian toàn lệnh 6.663 → 1.148 ms, RSS đỉnh 1.393.696 → 206.420 KiB. Số tam giác lưu trong BVH giảm từ 5.018.112 còn 264. Chưa lấy trung vị cho mật độ này.

32 kiểm thử Python của Atlas, ba kiểm thử xuất instance, check_smooth_add và test_native_input đều đạt.
