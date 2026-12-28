# P3.2 · Bảo vệ mặt sau và vùng chọn khi kéo

[Cảnh đối chứng](surface_demo.pipe) dùng ba phôi giống nhau. Hàng trên là mặt trước. Hàng dưới là cùng hình học sau khi lật. Cam dùng khoảng cách thẳng, xanh dùng đường đi trên cạnh lưới, vàng thêm mặt nạ mềm tại tâm.

```text
_blank = sphere(1,128,rings=80) | scale(1,1,.05)
_center = (0,0,.05)
_keep = [(_center,.37,1)]
_lift = modifier("lift","grab",_center,.84,(0,0,.49),surface=true,mask=_keep)
part = _blank | stack([_lift])
```

Cũng có thể gọi trực tiếp `_blank | grab(_center,.84,(0,0,.49),surface=true,mask=_keep)`.

- Mặc định `surface=false` và `mask=[]` giữ hành vi P3.1. Khi bật, Bob tìm đỉnh gần tâm nhất, tính cả đoạn từ tâm tới đỉnh đó rồi chạy Dijkstra đến giới hạn bán kính. Mỗi cạnh có trọng số bằng chiều dài hiện tại. Hai nét đối xứng và các vùng che dùng chung bảng kề trong một lần gọi.
- Mỗi vùng che có dạng `((x,y,z), bán kính, độ bảo vệ)`. Độ bảo vệ từ 0 đến 1 đạt tối đa tại tâm và giảm dần theo smoothstep. Các vùng chồng nhau lấy mức lớn nhất. Bob nhân độ dịch chuyển sau khi phối hai nét đối xứng với phần còn lại. Cách đo khoảng cách của mặt nạ giống cọ.
- `mirror=true` phản chiếu cọ. Muốn che cả hai phía, khai báo cả hai tâm mặt nạ. Mặt nạ tính lại theo tọa độ lưới ở mỗi bước và không được lưu thành thuộc tính đỉnh trong GLB.

## Giới hạn

Đường ngắn nhất theo cạnh phụ thuộc hướng và mật độ lưới. Phôi thưa có thể tạo vệt góc cạnh. Tâm nằm giữa hai lớp có thể chọn nhầm đỉnh. Nếu bán kính đủ lớn, nét kéo vẫn có thể đi vòng qua rìa sang mặt sau. Mặt nạ giảm chuyển động tại đỉnh, không chặn đường đi. Mỗi vùng che bổ sung một lần tìm khoảng cách. Chưa có bộ nhớ đệm qua các bước.

## Đối chiếu CPU Linux ngày 28/12/2026

```sh
bob eval --scene --out surface.glb --render surface.png bench/atlas/surface_demo.pipe
python bench/atlas/check_surface.py "$P32"
python bench/atlas/check_grab.py "$P32"
python bench/atlas/check_stack.py "$P31" "$P32"
python bench/atlas/core.py "$P31" "$P32" /tmp/bob-controls --runs 20
```

Phôi có 10.114 đỉnh, dày 0,10 tại tâm. Kéo 0,49 làm tâm mặt sau dịch 0,47082 ở chế độ cũ. Với khoảng cách theo cạnh, cả 4.993 đỉnh ở nửa sau giữ nguyên tọa độ GLB. Khi thêm mặt nạ, tâm mặt trước cũng giữ nguyên. Bài kiểm tra riêng đối chiếu từng góc tam giác với NumPy và heapq trên lưới tam giác có hai nét đối xứng và hai mặt nạ chồng nhau. Lệnh trực tiếp và stack cho GLB khớp từng byte. Bảy trường hợp đầu vào sai bị từ chối.

| Thử nghiệm | Trung vị eval_ms |
|---|---:|
| Phôi | 2,47 |
| Grab mặc định | 2,49 |
| Grab theo cạnh | 3,36 |
| Grab theo cạnh với một vùng che | 3,33 |

20 lượt mỗi cấu hình sau làm nóng, đảo thứ tự, không tính render hay ghi tệp. Chênh lệch nhỏ giữa hai dòng cuối chưa chứng minh lợi thế tốc độ. Các bài đo có chạy đồng thời với tác vụ khác. 80/80 PNG đối chứng khớp P3.1. Trung vị thời gian toàn lệnh thay đổi từ −1,34% đến +2,51% trên bốn cảnh.
