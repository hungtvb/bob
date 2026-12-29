# Bob X · Phiến lá cong

Lệnh `leaf()` dựng lưới kín ngay trong Bob. Gốc cuống ở (0,0,0), chiều dài theo X dương, chiều rộng theo Y. Độ cong `bend` từ −1 tới 1, góc xoắn `twist` từ −75° tới 75°. Số đoạn dọc được giới hạn trong 4–128. Mặc định làm mượt ở góc 48°. Chiều rộng là tham số tạo dáng, bề rộng thực còn phụ thuộc độ xoắn và vị trí các hàng đỉnh.

```text
blade = leaf(length=.18,width=.075,thickness=.0007,bend=.28,twist=-19,segs=24) | mat(color=(.09,.32,.03),roughness=.42)
```

[Ví dụ cành sáu lá](leaf_sprig.pipe) thêm gân giữa sáng màu, gân phụ bằng ống thuôn và vật liệu biến thiên theo vị trí. Lệnh cơ bản chỉ tạo gân giữa nổi trong hình học. GLB có gân hình học và vật liệu PBR, không nhúng bản đồ màu và độ nhám từ shader thủ tục của Bob.

```sh
"$BOB" eval --scene --out sprig.glb --size 1600x900 --render sprig.png bench/atlas/leaf_sprig.pipe
python bench/atlas/canopy.py --blades --alpha .58 --detail > blades.pipe
"$BOB" eval --size 1280x720 --render blades.png blades.pipe
python bench/atlas/check_leaf.py "$BOB" leaf-results
```

## Chi phí xem nhanh

[Đo trên Linux CPU 9 luồng](leaf_preview.csv), 480 × 270, tối đa 12 mẫu, adaptive 0,035. Một lượt khởi động rồi bốn cặp đảo thứ tự. Cả hai cảnh cùng seed, 4.900 lá, 880 đoạn thân cành, cùng góc máy và đèn. Cảnh mới dùng 4 dáng và 9 cỡ lá để giới hạn số lưới làm mượt. Nó thay cả hình dáng lẫn thông số vật liệu. Không nhân bản các ống gân phụ của mẫu cận cảnh lên cả cây.

| Mẫu | Lưới mẫu | Tam giác lưu | Trung vị toàn lệnh | RSS đỉnh trung vị |
| --- | ---: | ---: | ---: | ---: |
| Ellipsoid | 6 | 256 | 1,207 s | 55.394 KiB |
| Phiến cong | 38 | 16.048 | 1,646 s | 58.518 KiB |

Thời gian xem nhanh tăng 36,4%. Dùng `--blades` khi cần thấy rõ mép lá. Giữ mặc định cũ cho cảnh xa. Ở 720p, giới hạn 96 mẫu, riêng dò tia và khử nhiễu của cảnh mới mất khoảng 52,7 giây trong một lượt. Mẫu cành riêng có 19 phần kín, trong đó mỗi nhóm gân phụ gồm 14 ống rời.
