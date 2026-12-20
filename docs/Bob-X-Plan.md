# Bob X · Kế hoạch mở rộng Bob cho phim 3D

Mục tiêu đầu tiên là dựng cảnh cây và thành phố nhiều chi tiết với chi phí thấp hơn, giữ tương thích Bob-Pipe và bản CPU gọn nhẹ. Blender tiếp tục phụ trách biên tập, rig và các cảnh cần mô phỏng phức tạp.

## Mốc đo ban đầu

[Bndrwe/bob tại 0d3b2c1](https://github.com/Bndrwe/bob/tree/0d3b2c11114c93b06d7e8dbe5b3330d67846f4a5) · MIT, giữ thông báo bản quyền và giấy phép khi phân phối. Chạy bản Linux x86-64 0.1.8 trong dist, đối chiếu SHA256SUMS. Chưa biên dịch lại từ nguồn.

Mỗi cảnh chạy một lần làm nóng và năm lần đo bằng tiến trình mới. Trung vị theo cột, đơn vị ms, CPU 9 luồng, preview 8 mẫu/pixel. Tổng gồm khởi động, đọc cảnh và ghi PNG. Không dùng số liệu này để dự báo 4K.

| Cảnh | Tam giác | BVH | Truy vết | Khử nhiễu | Tổng |
|---|---:|---:|---:|---:|---:|
| 1.024 lá mô phỏng bằng ellipsoid | 270.336 | 269,2 | 210,3 | 53,1 | 591,5 |
| Bicycle | 25.356 | 30,4 | 478,1 | 73,3 | 873,55 |
| Emissive lights | 6.636 | 7,2 | 451,5 | 64,2 | 587,25 |

Chạy từ gốc repo bằng `python3 bench/atlas/run.py`. Để so sánh bản mới, chạy `python3 bench/atlas/run.py bazel-bin/bob > candidate.json`. Dữ liệu gốc ở bench/atlas/baseline.json.

## Thứ tự triển khai

1. **P0 · Khóa mốc đo.** Cài Bazel và bootstrap anthropics/rattle theo MODULE.bazel, ghim phiên bản compiler. Build //:bob, chạy bộ hồi quy bench/tests.sh với Sculta và check //:bob_proved. Bổ sung đo RAM cực đại, kích thước ảnh, thời gian đọc cảnh và số tam giác duy nhất. Đo lại hai bản xen kẽ trên cùng máy, cố định số luồng, camera, ánh sáng và số mẫu. Lưu PNG đối chứng.
2. **P0 · Dùng chung hình học.** src/lang.rt ở nhánh inst đang gọi transformed và set_part cho từng bản sao. src/render.rt dựng BVH trên mảng tam giác. Thử lưu một mesh gốc cùng các ma trận, tạo BVH cho từng mesh và BVH cấp cảnh cho các bản sao. Chuyển tia sang hệ tọa độ cục bộ, xử lý đúng pháp tuyến khi scale lệch trục. Khi thực hiện boolean hay sửa riêng một bản sao, tạo mesh độc lập. Giữ cách cũ cho vật phát sáng và đường xuất file trong thử nghiệm đầu. So sánh với bản cũ bằng cờ thử nghiệm mặc định tắt.
3. **P1 · Cây và đô thị.** Thử 1.024, 4.096 và 19.008 lá với 6 mẫu lá cong, tiếp đến các cửa sổ, cột đèn và cây trong 16 ô phố. Thêm mức chi tiết theo kích thước trên màn hình, giữ bóng và phản xạ ngoài khung hình. Kiểm tra cảnh camera chạy 120 frame để phát hiện nhấp nháy. Chỉ lưu lại BVH khi hình học không đổi. Khi thay đổi ma trận, cập nhật cấp cảnh.
4. **P1 · Chất lượng cận cảnh.** Kiểm tra vật liệu hiện có bằng cảnh quả cam, lá xuyên sáng, vỏ cây và đường ướt. Ưu tiên UV, bản đồ pháp tuyến và nhám ở những trường hợp bản hiện tại chưa đáp ứng. Đo sai lệch ảnh ở cùng số mẫu trước khi thử lấy mẫu thích ứng. Tách preview và render cuối.
5. **P2 · GPU và chuyển động.** Đo lại nhánh thử nghiệm tools/optix trên máy NVIDIA phù hợp. So thời gian gồm truyền dữ liệu và xuất ảnh với CPU. Chỉ triển khai thêm khi có lợi trên cảnh thực. Giữ bộ cài CPU độc lập. Sau đó thử phân cấp chuyển động cơ khí và xuất GLB sang Blender trước khi đầu tư vào IK, tóc hoặc vải.

## Điều kiện nhận thay đổi đầu tiên

- Mục tiêu thử nghiệm trên cảnh lá là giảm ít nhất 30% thời gian tổng và 40% RAM đỉnh. Hai cảnh đối chứng không tăng quá 5% thời gian trung vị sau khi đo lại đủ 20 lượt. Đây là ngưỡng đề xuất, chưa có kết quả tối ưu.
- So sánh hình học, tên part, vật liệu và ảnh khi dùng cùng seed. Kiểm tra xoay, scale lệch, chạm cạnh, bóng đổ, xuất GLB và sửa độc lập một bản sao. Điều tra mọi khác biệt ảnh trước khi bật mặc định.
- Nếu không đạt, giữ chế độ cũ. Đo riêng phần phân tích script, sao chép mesh, dựng BVH và truy vết trước khi chọn hướng tối ưu kế tiếp.

## Quản lý nhánh

Giữ main đồng bộ upstream. Nhánh plan/fast-render chứa kế hoạch và phép đo. Mỗi thay đổi engine mở một nhánh riêng với kết quả trước và sau. Không đẩy thay đổi lên repo gốc.
