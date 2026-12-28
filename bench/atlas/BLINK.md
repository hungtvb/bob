# Bob X P3.7 · Mí mắt và hai bề mặt ghép cặp

Bob-Pipe có thêm `sheet(rows,back=inner)`. Hai lưới phải cùng kích thước, mỗi cặp điểm tương ứng phải khác nhau. Bob nối các mép và giữ thứ tự đỉnh qua các tư thế. Dùng `wrap_u=true` cho vòng kín, tối thiểu ba cột. Chọn một trong hai cách khai báo mặt trong là `back` hoặc độ dày `t`. Người dựng cần kiểm tra thứ tự điểm và giao cắt.

[Cảnh chớp mắt](blink.pipe) dùng thời gian t của Bob. Hai mí có chung đường tiếp xúc ở tư thế nhắm. Từng lớp bám theo một mặt ellipsoid. Lòng trắng, viền mống mắt, đồng tử và các vân có hình học riêng. Dùng Head.obj trong bộ Bob-P36-Studies.zip hoặc dựng lại theo [P3.6](PRESSURE.md).

## Chạy từ thư mục gốc

```sh
bob eval --mesh Head.obj --frames 156 --fps 60 --size 960x540 --spp 12 --render blink.png bench/atlas/blink.pipe
python bench/atlas/check_blink.py bob Head.obj
python bench/atlas/blink.py bob Head.obj Blink.glb
python bench/check_glb.py Blink.glb
```

Bob dựng hình và render trực tiếp. Tiện ích Python dùng NumPy gọi Bob xuất năm tư thế và ghi bốn morph target cùng clip Blink vào GLB. Từ [P3.8](NATIVE-GLB.md), CLI có thể xuất GLB động trực tiếp. Giữ tiện ích này để đối chiếu. Tệp MP4 xem thử trước đó dùng 13 tư thế đã render theo lịch chớp, lệnh trên dựng lại mỗi khung.

Kiểm tra độc lập trong môi trường có Node.js, three 0.180.0 và gltf-validator 2.0.0-dev.3.10 bằng `node bench/atlas/check_blink.mjs Blink.glb`. Có thể chép riêng tệp kiểm tra vào thư mục có các gói này. Three.js chỉ dùng trong bước kiểm tra phát lại.

## Kiểm tra CPU Linux ngày 28/12/2026

- Kiểm tra hai cách dựng sheet, sáu đầu vào sai và 17 tư thế theo lịch. Bob render thử 10 khung ở 10 fps, 160 × 160. Kiểm tra 80/80 PNG đối chứng khớp P3.6 trên bốn cảnh, 20 cặp mỗi cảnh.
- GLB 2,6 giây, 8 mesh chuyển động. Không lỗi hoặc cảnh báo từ glTF Validator. Kiểm tra 156 khung trong Three.js. Khe lớn nhất tại các điểm đo khi nhắm dưới 0,00001 mm.
- Phép chiếu các tam giác quét giữa hai tư thế liên tiếp cho cận dưới khoảng cách tới nhãn cầu 0,073 mm và tới phần chi tiết mắt trong vùng chồng theo trục X là 0,209 mm. Đây là phép kiểm tra riêng cho hình học của mẫu này. Chưa có bộ giải va chạm tổng quát giữa da, lông mi và hốc mắt.
