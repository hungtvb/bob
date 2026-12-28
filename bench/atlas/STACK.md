# P3.0 · Modifier Stack trong Bob-Pipe

[Ba chai từ một phôi](modifier_demo.pipe) dùng chung tiết diện và đường quét. Chai trái tắt hai bước, chai giữa xoắn 95° và cao thêm 12%, chai phải thay góc xoắn thành −125° và giữ chiều cao gốc. Khi đổi chiều cao, chỉnh cả vị trí nắp trong `_tops`.

```sh
bob eval --scene --out flute.glb --render flute.png bench/atlas/modifier_demo.pipe
```

## Tái sử dụng công thức

Với `_blank` trong cảnh mẫu, có thể tạo hai biến thể độc lập như sau.

```text
_turn = modifier("turn","deform","twist",axis=z,angle=95,subdivs=5)
_height = modifier("height","scale",1,1,1.12)
_finish = modifier("finish","smooth",68,preview=false)
_recipe = [_turn,_height,_finish]
a = _blank | stack(_recipe,until="height")
b = _blank | stack(_recipe,order=["height","turn","finish"],disable=["turn"]) | move(2,0,0)
```

- Mỗi bước có tên duy nhất trong danh sách. Sau tên là phép toán trên part và các đối số như khi gọi trực tiếp.
- `enabled=false` tắt hẳn bước. `preview=false` bỏ bước khi xem nhanh. `final=false` bỏ bước khi dựng bản cuối. Ba cờ mặc định bật.
- `stack` theo cờ CLI `--preview`. Có thể chọn riêng bằng `preview=true` hoặc `preview=false`.
- `order` liệt kê đủ mỗi tên đúng một lần. `until` dừng sau bước chỉ định kể cả khi bước đó bị tắt.
- `disable` nhận danh sách tên. `replace=[modifier("height","scale",1,1,1.3)]` thay bước cùng tên trong lần gọi hiện tại. Phôi và công thức gốc vẫn dùng lại được.
- Đối số được tính lúc khai báo. Bob kiểm tra tham số riêng của phép toán khi chạy bước đó. Tắt một bước không tránh chi phí tạo đối số của nó.

Đây là tính năng trong ngôn ngữ Bob-Pipe. Giữ tệp .pipe để sửa tiếp. GLB chỉ chứa kết quả đã dựng. Chưa có giao diện kéo thả hoặc bộ nhớ đệm cho từng bước.

## Kiểm tra CPU Linux ngày 28/12/2026

```sh
python bench/atlas/check_stack.py "$P22E" "$P30"
python bench/atlas/stack_edit.py "$P22E" "$P30"
python bench/atlas/core.py "$P22E" "$P30" /tmp/bob-controls --runs 20
```

15 cảnh đối chiếu cho PNG và GLB khớp từng byte, kể cả khi dùng lại phôi. 10 trường hợp sai bị từ chối. GLB của cảnh ba chai cũng khớp với bản viết trực tiếp trên P2.2e.

Thử đổi góc từ 85° đến 104° với cùng binary P3.0, một lượt làm nóng rồi 20 cặp đảo thứ tự. Trung vị toàn lệnh eval kể cả khởi động và công cụ đo là 57,452 ms khi viết trực tiếp và 56,520 ms khi dùng stack. Trung vị RAM đỉnh đều 11.472 KiB. Phép đo này không bao gồm render hoặc xuất GLB và chưa chứng minh tăng tốc.

80/80 PNG đối chứng khớp ở 128 × 128, 3 mẫu mỗi pixel. Có hai lượt xem nhanh chạy đồng thời trong cảnh đầu nên số đo chỉ mang tính tham khảo.

| Cảnh | P2.2e (ms) | P3.0 (ms) |
|---|---:|---:|
| atelier | 1026,94 | 1024,41 |
| grove | 283,51 | 286,69 |
| bicycle | 274,21 | 269,65 |
| emissive_lights | 70,11 | 70,70 |
