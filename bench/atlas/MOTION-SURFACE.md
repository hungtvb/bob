# Bob X · Camera, chân dung và chia lưới

Đo trên CPU Linux với bản Rattle tối ưu, không chạy chứng minh hình thức. Bản đối chiếu là c70968e. Không đổi mặc định renderer.

## P3.22 · Chuyển động qua tán lá

Camera dịch 0,013 đơn vị mỗi khung, luôn nhìn về cùng một điểm, FOV 20°. Tán 4.900 lá alpha 0,58. So hai cách khử nhiễu ở 12 mẫu/pixel với ảnh tham chiếu 96 mẫu/pixel, seed 73, không khử nhiễu. Cả ba chuỗi có 16 khung ở 112 × 64. Hai bản Bob cho [cùng bảng số liệu](flicker.csv).

| Trung bình, thang RGB 0–255 | Thường | denoise_alpha | Giảm |
|---|---:|---:|---:|
| RMSE thay đổi sai số qua 15 cặp khung | 9,992 | 5,639 | 43,6% |
| RMSE màu | 19,223 | 11,854 | 38,3% |
| MAE tại viền | 13,333 | 9,492 | 28,8% |

Mỗi khung lấy ảnh thử trừ ảnh tham chiếu, sau đó đo RMSE của hiệu hai phần dư liên tiếp. Chỉ số này còn chịu nhiễu từ tham chiếu và không bám theo từng lá. Đây là phép đo cho tùy chọn đã có. Chưa thêm bộ lọc theo thời gian hay xác nhận kết quả khi zoom ở 1080p.

## S0.2 · Pháp tuyến

Trên Portrait.obj có 17.489 đỉnh, kiểm tra 104.592 góc tam giác GLB sau smooth(63). Dùng vị trí gốc để tránh làm tròn, dựng lại nhóm mặt kề theo cạnh, cộng pháp tuyến theo diện tích và góc tại đỉnh. Lệch tối đa 0,00000296°, sai số độ dài dưới 0,000000048. Chỉ áp dụng cho lưới tĩnh có vị trí đỉnh phân biệt sau chuyển sang float32. Chưa đo biến dạng khi nói.

## P4.0 · Chia lưới

```
body = box(2) | subsurf(2,strength=.45)
```

strength từ 0 đến 1 điều chỉnh từng cấp từ chia tuyến tính giữ góc tới Catmull–Clark. Mặc định 1. Với lưới hở, bật smooth_boundary=true để bo đỉnh có đúng hai cạnh biên theo trọng số 1/8, 6/8, 1/8 ở mức tối đa. Mặc định giữ vị trí biên. Có thể tách cấp xem nhanh và cấp xuất bằng stack hiện có.

```
_fast = modifier("fast","subsurf",1,strength=.45,final=false)
_fine = modifier("fine","subsurf",2,strength=.45,preview=false)
body = box(2) | stack([_fast,_fine])
```

GLB mặc định giống từng byte ở 9 trường hợp gồm hộp, cầu và tứ giác hở ở cấp 0, 1, 2. Chưa đo hiệu năng trên lưới lớn.

## Chạy lại từ gốc repo với NumPy và Pillow

Dùng [hướng dẫn tạo Portrait.obj](../../tools/atlas/MESH.md). Thư mục motion phải chưa tồn tại.

```sh
python bench/atlas/check_flicker.py "$BOB" motion
python bench/atlas/check_portrait_normals.py "$BOB" Portrait.obj
python bench/atlas/check_subdivision.py "$OLD_BOB" "$BOB"
python bench/atlas/check_stack.py "$OLD_BOB" "$BOB"
sh tools/atlas/test_native_input.sh "$BOB"
```
