# Bob X · Chia lưới, nối mềm và zoom 1080p

Ngày 30/12/2026. Linux CPU, bản Rattle tối ưu với --unproved. Mốc trước là ed90d9e. Chưa kiểm thử GPU hoặc chạy chứng minh hình thức.

## Tạo hình

Trung vị 20 lượt mỗi cấu hình, một lượt khởi động riêng, đảo thứ tự sau mỗi vòng. Tắt tác vụ render khác trong lần đo cuối. Đo elapsed_ms của eval từ [bảng số liệu](modeling_quality.csv). Không suy ra mức tăng tốc toàn bộ phim. RSS do wait4 ghi nhận có thể bao gồm bộ nhớ của tiến trình Python trước exec, không dùng để kết luận về RAM.

| Cảnh | Trước | Sau | Preview mới |
|---|---:|---:|---:|
| Cầu 48 đoạn, subdivision cấp 3 | 30,295 ms | 19,100 ms | 1,170 ms ở cấp 1 |
| Hai cầu nối mềm res 48 | 226,55 ms | 197,25 ms | 48,59 ms ở res 24 |

Bản xuất vẫn có 72.192 và 5.604 mặt. Preview giảm còn 4.512 và 1.406 mặt. Subdivision dùng một bảng tra chỉ số cạnh theo góc mặt. Nối mềm bỏ qua hàng ngoài dải khoảng cách và hạn chế kiểm tra trong khối. Đã bỏ cách tính thêm căn bậc hai trên từng hàng vì thử nghiệm đầu bị chậm. Cả hai thay đổi lõi chỉ được đo trên mẫu nêu trên.

Các tùy chọn xem nhanh, kích thước ô và bộ nhớ đệm có [hướng dẫn riêng](../../tools/atlas/SMOOTH_ADD.md). Với chốt rộng 0,115 trên khối hộp, giới hạn ô 0,04 nâng res 20 lên 59. Đỉnh cao nhất từ 1,284 lên 1,298 so với thiết kế 1,300. Chưa bảo đảm mọi cạnh nhỏ được giữ lại. Bộ nhớ đệm khớp 40/40 PNG khi đổi màu, khối gốc, vị trí khối thứ hai, bán kính và độ phân giải.

## Zoom

Cảnh 4.900 lá alpha 0,58. Ba khung 1920 × 1080 ở 12°, 11°, 10°, 6 mẫu/pixel. So khử nhiễu thường và tùy chọn denoise_alpha đã có. Không đổi bộ lọc mặc định. Ảnh chuẩn 128 mẫu không lọc dùng camera cùng tâm và góc thu hẹp để khớp vùng giữa 160 × 90 pixel. [Số liệu](zoom_1080.csv) chỉ đại diện vùng này.

| Trung bình | Thường | Alpha |
|---|---:|---:|
| RMSE màu | 10,390 | 7,349 |
| MAE gradient ở viền | 9,565 | 6,735 |
| RMSE thay đổi phần dư, hai cặp | 10,559 | 7,701 |

Hai cặp khung chỉ là kiểm tra ban đầu. Chưa đo nhấp nháy theo chuyển động của từng lá. CLI chỉ ghi chi tiết khung cuối, tổng dò tia và lọc ở 10° là 61,66 và 59,44 giây. Máy chạy đồng thời tác vụ khác, chưa thể kết luận bộ lọc nào nhanh hơn. Các ảnh được dựng trong lúc phát triển, trước khi hoàn tất tùy chọn cache và max_cell. Cảnh cây không gọi các phép tạo hình đã sửa.

## Chạy lại

Dùng Python 3, NumPy, Pillow và hai đường dẫn tuyệt đối tới Bob.

```sh
python bench/atlas/check_subdivision.py "$OLD" "$NEW"
python tools/atlas/check_smooth_add.py "$NEW"
python bench/atlas/check_stack.py "$OLD" "$NEW"
python bench/atlas/check_blend_cache.py "$NEW"
python bench/atlas/check_quality_modeling.py "$OLD" "$NEW" > modeling.csv
python bench/atlas/zoom_1080.py "$OLD" "$NEW" zoom-results
```
