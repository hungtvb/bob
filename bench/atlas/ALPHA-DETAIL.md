# Bob X P3.21 · Kiểm tra khi phóng lớn tán cây

Ngày 29/12/2026. Cảnh 4.900 lá có alpha 0,58. Dùng `--detail` trong trình tạo cảnh cây để xuất ảnh 2560 × 1440 với bộ lọc alpha, ngưỡng lấy mẫu thích ứng 0,035 và tối đa 96 mẫu mỗi pixel. Cách này dùng các tính năng sẵn có của Bob X. Không bật mặc định vì chi phí cao hơn.

```sh
python bench/atlas/canopy.py --shared --alpha 0.58 --detail > tree.pipe
"$P321" eval --render tree.png tree.pipe
```

## Cùng kích thước và góc nhìn

[Phép đo](alpha_detail.csv) dùng ảnh 256 × 144 để so hai chế độ với cùng ảnh chuẩn 256 mẫu tắt lọc của [P3.21](ALPHA-NOISE.md). Một seed mặc định, hai góc nhìn. RMSE đo sai số màu RGB, sai số cạnh đo chênh lệch gradient độ sáng trên cạnh mạnh. Các con số không đo trực tiếp độ nhiễu ở 1440p.

| Góc | Chế độ | Mẫu trung bình | RMSE | Sai số cạnh |
| --- | --- | ---: | ---: | ---: |
| Toàn cảnh 36° | Xem nhanh | 12 | 6,82 | 8,16 |
| Toàn cảnh 36° | Chi tiết | 46,49 | 3,03 | 3,65 |
| Cận cảnh 10° | Xem nhanh | 12 | 10,86 | 7,89 |
| Cận cảnh 10° | Chi tiết | 93,07 | 5,31 | 3,84 |

Góc cận có nhiều lá chồng lên nhau nên phần lớn pixel chạm gần giới hạn 96 mẫu. Với góc rộng ở 1280 × 720, bản chi tiết đạt trung bình 45,16 mẫu, thời gian dò tia và khử nhiễu cộng lại khoảng 44,9 giây trong một lượt CPU 9 luồng. Bản 12 mẫu ở cùng độ phân giải mất khoảng 7,5 giây cho hai bước này trong đợt đo P3.21 trước đó. Các lượt đo khác thời điểm chỉ có giá trị tham khảo.

## Tái hiện phép đo

Cần NumPy và Pillow. Dùng thư mục đầu ra mới. Có thể dùng lại thư mục ảnh tham chiếu P3.21 nếu đã có.

```sh
python bench/atlas/check_alpha_noise.py "$P320" "$P321" quality-results
python bench/atlas/check_alpha_detail.py "$P321" quality-results detail-results
```
