# Bob X · Theo dõi phát triển

Cập nhật ngày 30/12/2026 trên nhánh `feat/atlas-quality-modeling`. Đã kiểm tra P3.22, S0.2 và P4.0 trên CPU Linux. Chưa phát hành trên `main`.

## Nguyên tắc phát triển Bob X

Chọn những khả năng của Blender giúp dựng hình nhanh hơn hoặc đẹp hơn và giữ tốc độ render của Bob. Pino là một cảnh thử nhân vật trong bộ đo gồm cả xe, cây và kiến trúc.

- Tạo hình trước. Thử modifier có thể chỉnh lại, subdivision theo khoảng cách và tái sử dụng mesh. Đo riêng thời gian cập nhật khi sửa một tham số và bộ nhớ đỉnh.
- Vật liệu và ánh sáng. So ảnh cận và toàn cảnh dưới cùng ánh sáng. Cho phép bật riêng hiệu ứng tốn chi phí theo vật liệu. Đo cả cảnh không dùng hiệu ứng để phát hiện chi phí phát sinh.
- Chuyển động. Thử biến dạng khuôn mặt và khớp, kiểm tra độ ổn định qua nhiều khung và thời gian mỗi khung. Tách chi phí chuẩn bị khỏi chi phí lặp lại.
- Trước khi đổi mặc định, so hai bản Bob trên cùng máy, số luồng, cảnh, camera, độ phân giải, seed, số mẫu và khử nhiễu. Đo riêng preview và ảnh cuối. Báo trung vị thời gian từ lúc chạy đến lúc ghi ảnh, RAM đỉnh và ảnh đối chiếu. Đề xuất áp dụng ngưỡng tăng tối đa 5% sau 20 lượt trên cảnh đối chứng. Nếu vượt, giữ đường render cũ và tối ưu tiếp.

Pino trên Bob 0.1.8 có 187.220 tam giác, 960 × 1080, 28 mẫu, 9 luồng. Một lượt mất 10,70 giây cho BVH, truy vết và khử nhiễu. Chưa đo tổng thời gian hay so tốc độ với Blender trong cùng điều kiện.

## Nhánh tạo hình · [Sculpt S0.1](../tools/atlas/SCULPT.md)

- [x] Cọ Grab, Inflate, Pinch, Crease, Smooth, mặt nạ và đối xứng X bằng Python/NumPy.
- [x] Thử Catmull-Clark, hai morph target và đối chiếu ba góc đầu người trên lưới MakeHuman CC0.
- [x] Kiểm tra dùng chung trên tấm phù điêu do Bob render. Ảnh chân dung dùng Blender Cycles.
### [S0.2 · Đang kiểm tra](../tools/atlas/MESH.md)

- [x] Cọ theo đường đi trên cạnh lưới, kiểm thử hai lớp sát nhau.
- [x] Bob 0.1.8 đọc OBJ qua inspect và render qua loft gần đúng. Python xuất GLB có hai morph target.
- [x] Đối chiếu GLB với lưới NumPy tại Structure 1, Smile 0,8. Sai lệch vị trí lớn nhất 0,000015 mm. Pháp tuyến sau trộn lệch tối đa 2,28 độ.
- [x] Build và kiểm thử `--mesh` trên [CI](https://github.com/hungtvb/bob/actions/runs/50611959227) và máy cục bộ.
- [x] [Pháp tuyến native trên chân dung](../bench/atlas/MOTION-SURFACE.md) lệch dưới 0,000003° ở 104.592 góc tam giác.

### [S0.3 · Nối mềm](../tools/atlas/SMOOTH_ADD.md)

- [x] `smooth_add` tùy chọn, kiểm tra lưới kín, đo thời gian và xuất GLB.
- [x] Giới hạn bước lưới, bỏ qua hàng xa bề mặt và tái sử dụng một kết quả nối mềm qua nhiều khung.
- [ ] Kiểm tra bảo toàn chi tiết trên nhiều dạng lưới và chỉ lấy mẫu gần chỗ nối.

## Kiểm tra P1.2 · [Báo cáo vật liệu](../tools/atlas/BRUSH.md)

- [x] Ghi lại Bazel 9.3.1, ghim mã nguồn Rattle trong [script build](../tools/atlas/build_native.sh) và chạy phân tích phụ thuộc.
- [x] Build `//:bob` với Rattle đã lưu từ CI.
- [x] Dùng [Meridian 04](../tools/atlas/CALIBRE.md) làm cảnh đối chứng, lưu hai góc hero và macro trên bản gốc và bản tự biên dịch.
- [x] Rà soát [renderer](../src/render.rt) và [tham số vật liệu](../src/lang.rt) cho vàng hồng, thép và phản xạ có hướng. Ghi rõ phần đã có, lỗi tái hiện được và phần cần sửa.
- [x] Thử thay đổi đầu tiên trong lõi, kiểm tra hồi quy và ghi kết quả vào nhật ký trước khi đánh dấu hoàn thành.

## Lộ trình renderer

Mỗi mốc cần có bằng chứng ở cột cuối và kết quả kiểm thử trước khi đánh dấu xong.

| Mốc | Trạng thái | Nội dung | Tiêu chí nghiệm thu đề xuất |
|---|---|---|---|
| P1.2 | Đạt thử nghiệm Linux | Vật liệu PBR | Build từ nguồn, đối chiếu hướng vân thép và độ nhám vàng hồng dưới cùng nguồn sáng, lưu ảnh và thời gian |
| P1.3 | [Đạt thử nghiệm Linux](../tools/atlas/SURFACE.md) | Chi tiết bề mặt | So sánh vân phay, xước nhỏ và da ở hai khoảng cách, kiểm tra nhấp nháy khi đổi góc |
| P1.4 | [Đạt thử nghiệm Linux](../tools/atlas/LIGHTING.md) | Ánh sáng | So sánh HDRI và đèn studio, đo nhiễu trong vùng tối và vùng phản chiếu với cùng số mẫu |
| P1.5 | [Đạt thử nghiệm Linux](../tools/atlas/CRYSTAL.md) | Kính và khúc xạ | Thêm kính mặt đồng hồ, đối chiếu độ rõ của kim và phản xạ ở góc thẳng và góc xiên |
| P1.6 | [Đạt thử nghiệm Linux](../tools/atlas/SAMPLING.md) | Lấy mẫu thích ứng và khử nhiễu | Đo thời gian và sai số so với ảnh nhiều mẫu, kiểm tra răng nhỏ và vạch phút có mất chi tiết không |
| P2.0 | [Đạt thử nghiệm CPU](../bench/atlas/CORE.md) | Tối ưu lõi renderer | Đo CPU, RAM và thời gian dựng BVH trên Meridian và bộ cảnh gốc, đánh giá riêng GPU nếu có phần cứng phù hợp |
| P2.1 | [Đạt thử nghiệm CPU](../bench/atlas/TRACE.md) | Truy vết HDRI | 120 cặp PNG khớp, kiểm tra 1 và 8 mẫu môi trường, 3 cảnh đối chứng |
| P2.2 | [Đạt thử nghiệm CPU](../bench/atlas/SHARED.md) | BVH hai cấp, bật bằng `inst(...,shared=true)` | Một nhóm có chung góc xoay và scale, 40 cặp Grove và 80 cặp đối chứng |
| P2.2b | [Đạt thử nghiệm CPU](../bench/atlas/BATCHES.md) | Nhiều nhóm và biến đổi riêng | 6 mẫu, scale lệch, đo RAM khi đọc cảnh, khớp 120 khung |
| P2.2c | [Đạt thử nghiệm CLI Linux](../bench/atlas/LAZY.md) | Trì hoãn nhân bản mesh | Giảm RAM đọc cảnh, kiểm tra thứ tự part, JSON, GLB, STL, OBJ và 120 khung |
| P2.2d | [Đạt thử nghiệm CLI Linux](../bench/atlas/FRAME_CACHE.md) | Tái sử dụng BVH giữa các khung | 4 chuỗi 120 khung khớp. Tắt mặc định vì cần thêm RAM |
| P2.2e | [Đạt thử nghiệm CPU](../bench/atlas/REFIT.md) | Cập nhật hộp bao và dựng lại khi chất lượng giảm | Đã thử 4 chuỗi 120 khung và đo 20 cặp trên 5 cấu hình. Tắt mặc định |
| P2.3 | Chờ phần cứng | Đo [OptiX](../tools/optix/README.md) | So tổng thời gian, ảnh và bộ nhớ ở cảnh được hỗ trợ. Giữ bản CPU độc lập |
| P3.0 | [Đạt thử nghiệm CPU](../bench/atlas/STACK.md) | Modifier Stack trong Bob-Pipe | Dùng lại phôi, thay bước, đổi thứ tự, tách preview và final |
| P3.1 | [Đạt thử nghiệm CPU](../bench/atlas/GRAB.md) | Grab native và đối xứng X | Đã thử trên đầu mèo 40.962 đỉnh |
| P3.2 | [Đạt thử nghiệm CPU](../bench/atlas/SURFACE.md) | Mặt nạ mềm và khoảng cách theo cạnh | 4.993 đỉnh mặt sau giữ nguyên trên phôi thử |
| P3.3 | [Đạt thử nghiệm CPU](../bench/atlas/INFLATE-PINCH.md) | Inflate và Pinch native | Bốn nét trên vành tai, giữ nguyên 40.962 đỉnh |
| P3.4 | [Đạt thử nghiệm CPU](../bench/atlas/CREASE-SMOOTH.md) | Crease và Smooth cục bộ | 9.821 đỉnh mặt trong mí giữ nguyên |
| P3.5 | [Đạt thử nghiệm CPU](../bench/atlas/CURVE-STROKES.md) | Nét cọ liên tục theo đường cong | 3 lượt thay 56 nét điểm trên mí trên, 40,60 ms so với 95,31 ms |
| P3.6 | [Đạt thử nghiệm CPU](../bench/atlas/PRESSURE.md) | Điều khiển lực dọc nét | Thử mí và tượng đầu, kiểm tra nội suy và đối xứng |
| P3.7 | [Đạt thử nghiệm CPU](../bench/atlas/BLINK.md) | Mí mắt ghép cặp trong Bob-Pipe | Bob dựng và render, Python đóng gói hoạt ảnh GLB |
| P3.8 | [Đạt thử nghiệm CPU](../bench/atlas/NATIVE-GLB.md) | Xuất hoạt ảnh GLB trực tiếp từ Bob | 0,671 giây với 5 tư thế dùng lại ở 22 mốc |
| P3.9 | [Đạt thử nghiệm CPU](../bench/atlas/MOTION.md) | Kênh chuyển động vật rắn | 151 mốc xe ben, 80/80 PNG khớp |
| P3.10 | [Đạt thử nghiệm CPU](../bench/atlas/HIERARCHY.md) | Khớp cha con trong GLB động | Máy xúc 181 mốc, Atelier +0,51% so với P3.8 |
| P3.11 | [Đạt thử nghiệm CPU](../bench/atlas/STATIC-JOINTS.md) | Giữ cây khớp trong GLB tĩnh | 31 mesh × 9 tư thế, sai số dưới 0,48 µm |
| P3.12 | [Đạt thử nghiệm CPU](../bench/atlas/HYDRAULICS.md) | Xi-lanh tự bám hai chốt | 361 tư thế chỉnh tay và 361 mốc phát trong Three.js |
| P3.13 | [Đạt kiểm tra khớp](../bench/atlas/JOINT-LIMITS.md) | Giới hạn hành trình và góc khớp | Grove chậm 4,68% khi đo riêng |
| P3.14 | [Đạt thử nghiệm CPU](../bench/atlas/GROVE-BVH.md) | Tối ưu chia BVH ba trục | Grove giảm 8,79% toàn lệnh so với P3.13 |
| P3.15 | [Đạt thử nghiệm CPU](../bench/atlas/PROFILE-720P.md) | Tái sử dụng bộ đệm khử nhiễu và chia luồng RGB | 720p, 3 mẫu mỗi pixel. Thời gian Bicycle giảm 6,08%, Emissive Lights giảm 3,17% |
| P3.16 | [Đã đo CPU](../bench/atlas/RAY-TRACE.md) | Bỏ tính vật liệu khi bị che, dùng lại kết quả GGX | 720p, 12 mẫu mỗi pixel. Toàn lệnh giảm 5,87% ở Bicycle và 8,92% ở Emissive Lights |
| P3.17 | [Đã đo CPU](../bench/atlas/GROVE-720P.md) | Tách chi phí truy vấn trên Grove | Bật dùng chung giảm thời gian 13,63% ở 720p và 77,87% ở preview |
| P3.18 | [Đã đo CPU](../bench/atlas/CANOPY.md) | Tán cây 5 tầng, 4.900 lá | Dùng chung cho lá đục giảm thời gian từ 7,44 xuống 4,77 giây ở 720p. Lá truyền sáng vẫn mở rộng |
| P3.19 | [Đã đo CPU](../bench/atlas/TRANSMISSION.md) | Dùng chung hình học cho lá và kính truyền sáng | Tán cây 720p giảm 33,28% thời gian và 26,92% RSS đỉnh |
| P3.20 | [Đã đo CPU](../bench/atlas/ALPHA.md) | Hình học dùng chung cho vật liệu alpha | Tán cây alpha 0,58 giảm 39,07% thời gian và 26,94% RSS đỉnh |
| P3.21 | [Đã đo CPU](../bench/atlas/ALPHA-NOISE.md) | Khử nhiễu tùy chọn cho cảnh có alpha | Cải thiện sai số màu và cạnh ở 6/6 cặp ảnh. Lọc thêm 3,95 ms ở 720p |
| P3.21 bổ sung | [Đã kiểm tra cận cảnh](../bench/atlas/ALPHA-DETAIL.md) | Tùy chọn --detail cho tán cây | Cận cảnh 10° giảm RMSE từ 10,86 xuống 5,31 so với 12 mẫu |
| P3.21 lá | [Đã kiểm tra CPU](../bench/atlas/LEAF-BLADE.md) | Lệnh leaf() và mẫu cành cận | Bật --blades cho tán cây. Preview tăng 36,4% |
| P3.22 | [Đã đo CPU](../bench/atlas/MOTION-SURFACE.md) | Camera chuyển động, 16 khung | Bật denoise_alpha giảm 43,6% sai số biến thiên ở 112 × 64 |
| P4.0 | [Đã kiểm tra CPU](../bench/atlas/MOTION-SURFACE.md) | Chia lưới với strength và smooth_boundary | 9 GLB mặc định trùng từng byte |
| P3.23 | [Đã đo CPU](../bench/atlas/QUALITY-MODELING.md) | Zoom 1080p, ba góc | RMSE màu vùng giữa giảm 29,3% khi bật denoise_alpha |
| P4.1 | [Đã đo CPU](../bench/atlas/QUALITY-MODELING.md) | Subdivision, S0.3, preview và cache | 20 lượt mỗi chế độ, 40/40 ảnh cache khớp |
| Đợt tiếp | Đề xuất | Ghép biên NURBS và chia lưới thích ứng | Kiểm tra khe hở và liên tục tiếp tuyến trên biên khác mật độ |


Mục tiêu thời gian tham khảo cho Meridian là 1–3 giây khi xem nhanh, 10–30 giây cho ảnh sản xuất. Chế độ điện ảnh ưu tiên chất lượng. Chưa xác nhận các mục tiêu này trên mọi cảnh.

## Kết quả đã có trên nhánh phát triển

Các tiện ích tạo hình dưới đây dùng Python và Bob-Pipe. Từ P1.2, các phép đo renderer dùng bản tự biên dịch. Mốc hoàn thành thử nghiệm không đồng nghĩa với hoàn thành tính năng native.

| Mốc | Kết quả và bằng chứng | Giới hạn còn mở |
|---|---|---|
| P0.1 | [Mốc đo CPU và GLB dùng chung mesh](../bench/atlas/README.md) | BVH hai cấp trong renderer được thử riêng ở P2.2 |
| P0.2 | [Máy ảnh Atlas 35](../tools/atlas/STUDIO.md) | Đối chiếu sản phẩm mẫu |
| P0.3–P0.5 | [Mai vàng](../tools/atlas/MAI.md), [vật liệu](../tools/atlas/botanical.py) | GLB chưa thể hiện đầy đủ shader của Bob |
| P0.6–P0.8 | [Atlas GT và API Hypercar](../tools/atlas/MODELING.md) | API giới hạn trong họ Atlas GT, chế độ Fast giảm số mẫu |
| P0.9 | [NURBS, Sora và Kestrel](../tools/atlas/FREEFORM.md) | Chưa tự ghép biên bất kỳ |
| P1.0 | [G0, G1, G2](../tools/atlas/CONTINUITY.md) | Yêu cầu biên tương thích |
| P1.1 | [Chia lưới thích ứng](../tools/atlas/ADAPTIVE.md) | Mẫu G2 giảm từ 33.644 còn 17.004 tam giác, thời gian giảm ít |
| Meridian 04 | [85 chi tiết, 8 nhóm chuyển động](../tools/atlas/CALIBRE.md) | Kim và bộ cân bằng được điều khiển riêng, chưa có bộ thoát |

## Nhật ký và cách cập nhật

Sau mỗi mốc, cập nhật trạng thái, đánh dấu các việc đã kiểm chứng và thêm một dòng nhật ký kèm liên kết commit hoặc báo cáo. Ghi cả kết quả không đạt và việc còn mở. Khi chuyển nhánh, mang theo tài liệu này.

| Ngày | Phiên bản | Kiểm tra | Kết quả và việc tiếp theo |
|---|---|---|---|
| 30/12/2026 | [P3.23 và P4.1](../bench/atlas/QUALITY-MODELING.md) | Zoom và tạo hình | Còn đo chuỗi dài, vùng ngoài tâm và chi phí RAM |
| 30/12/2026 | [Cơ cấu gầu bốn khâu](../bench/atlas/HYDRAULICS.md) | Đòn lắc, thanh nối và điều khiển Three.js | Kiểm tra 1.009 mốc phát và 1.351 tư thế chỉnh tay |
| 29/12/2026 | [Máy xúc](../bench/atlas/HYDRAULICS.md) | Bổ sung xi-lanh, ty piston và tai chốt gầu | 3 cụm thủy lực, 37 mesh, thử giới hạn góc và độ lồng ty |
| 29/12/2026 | [Camera, chân dung và chia lưới](../bench/atlas/MOTION-SURFACE.md) | P3.22, S0.2, P4.0 | Kiểm tra chuyển động, pháp tuyến và tương thích GLB |
| 29/12/2026 | [Phiến lá cong](../bench/atlas/LEAF-BLADE.md) | Cuống, gân giữa và độ xoắn | Mẫu cành GLB 19 phần kín, kiểm tra 4.900 lá dùng chung |
| 29/12/2026 | [P3.21 bổ sung](../bench/atlas/ALPHA-DETAIL.md) | Kiểm tra viền lá khi phóng lớn | Lấy mẫu thích ứng tới 96 mẫu, giữ mặc định xem nhanh |
| 29/12/2026 | [P3.21](../bench/atlas/ALPHA-NOISE.md) | Thêm denoise_alpha cho bộ lọc à trous | Hai góc, ba seed và ảnh chuẩn 256 mẫu. Giữ mặc định cũ |
| 29/12/2026 | [P3.20](../bench/atlas/ALPHA.md) | Chia sẻ hình học với alpha, kiểm tra viền và chuyển động | 20 ảnh 720p khớp theo mức alpha |
| 29/12/2026 | [P3.19](../bench/atlas/TRANSMISSION.md) | Tích lũy độ truyền sáng qua nhiều bản sao, ổn định tiếp xúc với sàn | 20 ảnh tán cây 720p khớp theo vật liệu |
| 29/12/2026 | [P3.18](../bench/atlas/CANOPY.md) | So sánh 4 cấu hình tán cây, đo riêng bóng | 16 lượt thường và 8 lượt có đồng hồ. Giữ nguyên lõi |
| 29/12/2026 | [P3.17](../bench/atlas/GROVE-720P.md) | Đo 64 lượt Grove, 8 lượt phân loại truy vấn | Ảnh khớp theo kích thước. Giữ thử nghiệm dừng bóng sớm ngoài lõi |
| 29/12/2026 | [P3.16](../bench/atlas/RAY-TRACE.md) | Thử hai phương án dò tia, bỏ phép thử hộp bao gốc | 40 ảnh đo 720p khớp theo cảnh, 32 ca hồi quy và 4 cảnh preview khớp |
| 29/12/2026 | [P3.15](../bench/atlas/PROFILE-720P.md) | So sánh ba bản ở 720p và kiểm tra màu | 36 ảnh đo khớp theo cảnh, 2 ảnh 12 mẫu khớp P3.14 |
| 29/12/2026 | [P3.14](../bench/atlas/GROVE-BVH.md) | Dựng BVH và chi phí từng giai đoạn | 126 ảnh Grove và 80 cặp đối chứng khớp. Chưa tái hiện ổn định mức chậm 4,68% cũ |
| 28/12/2026 | [P3.13](../bench/atlas/JOINT-LIMITS.md) | Giới hạn góc, hành trình và kéo qua vùng cấm | 80/80 PNG khớp, cần điều tra Grove |
| 28/12/2026 | [P3.12](../bench/atlas/HYDRAULICS.md) | Lệnh hydraulic, liên kết GLB và demo ngoại tuyến | 80/80 PNG khớp, thời gian Grove biến động |
| 28/12/2026 | [P3.11](../bench/atlas/STATIC-JOINTS.md) | Kiểm tra GLB tĩnh, clip, OBJ, STL và ảnh | 80/80 PNG và 3 clip khớp P3.10 |
| 28/12/2026 | [P3.10](../bench/atlas/HIERARCHY.md) | Khớp máy xúc, piston và tiếp xúc mặt đất | 80/80 PNG khớp P3.8, Haul và Blink khớp P3.9 |
| 28/12/2026 | [P3.9](../bench/atlas/MOTION.md) | Quay bánh xe, bản lề, kết hợp morph và TRS | GLB mẫu bánh xe giảm 95,9%. Theo dõi thời gian Atelier |
| 28/12/2026 | [P3.8](../bench/atlas/NATIVE-GLB.md) | Xuất Blink bằng Bob, 64 mảng độ lệch khớp P3.7 | 80/80 PNG khớp, 156 khung phát trong Three.js |
| 28/12/2026 | [P3.7](../bench/atlas/BLINK.md) | Bob tự chạy cảnh chớp mắt theo thời gian, kiểm tra GLB 156 khung | 80/80 ảnh đối chứng khớp P3.6 |
| 28/12/2026 | [P3.6](../bench/atlas/PRESSURE.md) | 41,55 ms với lực biến thiên so với 40,84 ms lực cố định trên mí | Tượng đầu 70.514 đỉnh, 80/80 ảnh đối chứng khớp |
| 28/12/2026 | [P3.5](../bench/atlas/CURVE-STROKES.md) | Đo 20 cặp trên cùng bản Bob, độ dịch chuyển trung bình chênh 0,27% | 9.821 đỉnh mặt trong giữ nguyên, độ gợn giảm trên 41 cột giữa |
| 28/12/2026 | [P3.4](../bench/atlas/CREASE-SMOOTH.md) | 94,78 ms dựng mí trên sau 56 nét | 80/80 ảnh đối chứng khớp P3.3 |
| 28/12/2026 | [P3.3](../bench/atlas/INFLATE-PINCH.md) | Bốn nét thêm 4,75 ms theo trung vị eval khi đo riêng | 80/80 ảnh đối chứng khớp P3.2 |
| 28/12/2026 | [P3.2](../bench/atlas/SURFACE.md) | Đo trên phôi 10.114 đỉnh, 3,33 ms với một vùng che | 80/80 ảnh đối chứng khớp P3.1 |
| 28/12/2026 | [P3.1](../bench/atlas/GRAB.md) | Bốn bước Grab thêm 4,71 ms theo trung vị eval | 80/80 ảnh đối chứng khớp P3.0 |
| 28/12/2026 | [P3.0](../bench/atlas/STACK.md) | 15 cặp PNG và GLB khớp, 80/80 ảnh đối chứng khớp | Đổi góc xoắn trên cảnh ba chai mất trung vị 56,52 ms cho toàn lệnh eval |
| 28/12/2026 | [P2.2e](../bench/atlas/REFIT.md) | 480 cặp PNG chuỗi dài khớp, 20 lượt đo mỗi cấu hình ngắn | Tịnh tiến 19.008 lá giảm 4,42% toàn lệnh. Đảo vị trí mạnh ở 1.024 lá tăng 1,27%. Chưa có GPU NVIDIA trong môi trường đo |
| 28/12/2026 | [P2.2d](../bench/atlas/FRAME_CACHE.md) | 20 cặp chuỗi 4 khung trên mỗi cấu hình chính, 480 cặp PNG ở chuỗi dài | Camera giảm 50,0% thời gian khi chưa chia sẻ mesh và 8,3% khi đã chia sẻ ở chuỗi ngắn. Chuyển động vẫn dựng lại cây cấp cảnh |
| 27/12/2026 | [P2.2c](../bench/atlas/LAZY.md) | 20 cặp mỗi cấu hình, cùng bật shared, đo RSS bằng tiến trình C | 1.056 lá giảm 84,32% RAM eval và 73,19% RAM preview. Xuất toàn cảnh vẫn cần dựng đủ mesh |
| 27/12/2026 | [P2.2b](../bench/atlas/BATCHES.md) | 1.056 lá, 20 cặp, camera chạy riêng 120 khung trên 96 lá | Giảm 79,75% toàn lệnh và 74,31% RSS render. RSS khi chỉ eval tăng 1.160 KiB. Mặc định vẫn tắt |
| 27/12/2026 | [P2.2](../bench/atlas/SHARED.md) | 120 cặp PNG khớp. GLB 1.024 lá giữ nguyên | Grove giảm 78,21–83,47% toàn lệnh và 76,09–84,05% RAM đỉnh. Trình đọc còn nhân bản mesh, tính năng tắt mặc định |
| 27/12/2026 | [P2.1](../bench/atlas/TRACE.md) | 20 cặp mỗi cấu hình, sáu cấu hình | Truy vết HDRI giảm 4,24–8,49%, toàn lệnh giảm 0,72–1,83% ở các cảnh HDRI. Cảnh đối chứng tăng tối đa 3,02%. Tiếp theo đo instancing native |
| 27/12/2026 | [P2.0](../bench/atlas/CORE.md) | 80 cặp preview và một ảnh Atelier 864 × 864 khớp từng byte. Đã đo CPU, RSS và dựng cây trên 4 cảnh | Toàn lệnh Grove giảm 6,6%. Ba cảnh khác thay đổi dưới 1,3%. GPU chưa có thiết bị. Đề xuất đo riêng truy vết và chi phí CLI ở bước sau |
| 27/12/2026 | [P1.6](../tools/atlas/SAMPLING.md) | Atelier 288 × 288, 6 seed, thời gian trung vị giảm 20,7% khi bật lấy mẫu thích ứng. Lọc 50% cho MAE thấp nhất trong ba mức | Giữ mặc định. Cần kiểm tra thêm cảnh, chuyển động và RAM ở P2.0 |
| 27/12/2026 | [Atelier](../tools/atlas/atelier.py) | Chỉnh mẫu Meridian sau P1.5. 182 nhóm, vỏ thấp hơn, đệm da, ánh sáng phản chiếu mềm. Giữ camera oblique cũ | Cảnh riêng, giữ renderer P1.5 và bài đo gốc. P1.6 vẫn là mốc tiếp theo |
| 27/12/2026 | [P1.5](../tools/atlas/CRYSTAL.md) | Kiểm tra kính hai góc, sửa bóng kính phẳng. Bốn phép đo lệch dự đoán dưới 0,7 điểm phần trăm | Thêm kính tăng 21–36% thời gian preview. P1.6 thử giảm chi phí lấy mẫu |
| 27/12/2026 | [P1.4](../tools/atlas/LIGHTING.md) | Đèn studio và HDRI qua 8 seed. Mặc định giữ nguyên ảnh và chênh thời gian dưới 2% ở preview | HDRI ×2 giảm 6,8% nhiễu kim loại, thêm 10,2% thời gian so với ×1. Studio ít nhiễu nhất. Tiếp theo P1.5 |
| 27/12/2026 | [P1.3](../tools/atlas/SURFACE.md) | Vân phay, xước và da qua 7 góc ở hai khoảng cách. 32/32 Python và kiểm tra native đạt | Preview cảnh cũ trùng ảnh, hero 874 ms, macro 886 ms. Còn đo chi phí bật vân và RAM. Tiếp theo P1.4 |
| 27/12/2026 | [P1.2](../tools/atlas/BRUSH.md) | 32/32 Python, native input và smooth_add đạt. Hai góc cũ giữ nguyên ảnh | Preview hero 692 ms, macro 845 ms. Còn đo RAM và ảnh cuối. Tiếp theo P1.3 |
| 20/12/2026 | [Định hướng](#nguyên-tắc-phát-triển-bob-x) | Ghi mốc thử Pino và tiêu chí tốc độ | Cần đo lặp lại trên nhiều loại cảnh |
| 23/12/2026 | [S0.3](../tools/atlas/SMOOTH_ADD.md) | Bazel, kiểm thử native, 32/32 Python đạt | Trung vị dựng 5 lượt ở res 48 là 240 ms. Cần tối ưu trước khi áp dụng cho animation |
| 20/12/2026 | [GitHub Actions](../.github/workflows/atlas-native.yml) | Tách AnTT, stage 1, compiler và Bob thành bốn job Ubuntu, giữ artifact 3 ngày | Chờ xác minh lần chạy đầu. Xem [Actions](https://github.com/hungtvb/bob/actions/workflows/atlas-native.yml) |
| 20/12/2026 | [Môi trường native](../tools/atlas/MESH.md) | Bazel --nobuild đạt, 32/32 kiểm thử Python đạt | AnTT bị SIGKILL. Máy 9,7 GiB không swap, bước std cần khoảng 17 GB. Chưa đo render native |
| 20/12/2026 | [Sculpt S0.2](../tools/atlas/MESH.md) | 32/32 kiểm thử Python đạt. Preview bằng loft ở 720 × 810, 20 mẫu, 5,08 giây cho BVH, truy vết và khử nhiễu | Chưa xác nhận cờ native |
| 20/12/2026 | [Sculpt S0.1](../tools/atlas/sculpt.py) | 30/30 kiểm thử Python đạt. Đầu người 17.489 đỉnh, 17.432 mặt tứ giác | Chưa có rig. P1.2 vẫn mở |
| 20/12/2026 | [Meridian 04 · d881eff](https://github.com/hungtvb/bob/commit/d881eff4f0d8597034d7dd30a3cd7e9aaaac409f) | 25/25 kiểm thử Python đạt khi rà soát. Lượt render trước ở 1080 × 1080, 14 mẫu/pixel, 9 luồng | Hero 19,3 giây, macro 33,3 giây. Đo lại có kiểm soát trước P1.2 |

Chạy `python -m unittest discover -s tools/atlas -p 'test_*.py'` từ gốc repo. Các phép đo Meridian phía trên cộng thời gian BVH, truy vết và khử nhiễu của một lượt. Khi so sánh, giữ nguyên máy, số luồng, góc máy, độ phân giải, ánh sáng và số mẫu trừ biến cần thử. Chạy nóng rồi đo xen kẽ ít nhất năm lượt mỗi bản. Báo trung vị và tách thời gian toàn tiến trình khỏi thời gian render.

---

## Kế hoạch gốc và số liệu ban đầu

Phần dưới giữ nguyên các ưu tiên ban đầu để đối chiếu. Ký hiệu P0/P1/P2 ở đây là nhóm ưu tiên cũ. Trạng thái hiện hành nằm ở các bảng phía trên.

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
