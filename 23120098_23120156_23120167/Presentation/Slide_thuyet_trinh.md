# ĐỒ ÁN MÔN HỌC: THỊ GIÁC MÁY TÍNH
## ĐỀ TÀI: BALL DETECTION AND TRACKING IN SPORTS VIDEO

---

## SLIDE 1: TRANG TIÊU ĐỀ (TITLE SLIDE)
*   **Trường:** Đại học Khoa học Tự nhiên, ĐHQG-HCM
*   **Khoa:** Công nghệ Thông tin
*   **Tên đề tài:** Topic 2.5 - Ball Detection and Tracking in Sports Video
*   **Nhóm sinh viên thực hiện:**
    1.  Hoàng Kim Trí (23120098)
    2.  Đỗ Trần Minh Phúc (23120156)
    3.  Nguyễn Gia Thịnh (23120167)
*   **Giảng viên hướng dẫn:** [Điền tên Thầy/Cô hướng dẫn vào đây]

---

## SLIDE 2: ĐỘNG LỰC NGHIÊN CỨU (MOTIVATION)
*   **Phân tích thể thao tự động:** Nhu cầu phân tích tự động các trận đấu (bóng đá, bóng rổ, tennis) ngày càng tăng cao.
*   **Hỗ trợ trọng tài và huấn luyện viên:**
    *   Xác định bóng qua vạch vôi (Goal-line), lỗi việt vị.
    *   Thống kê thời lượng kiểm soát bóng (Possession), sơ đồ nhiệt di chuyển của bóng.
    *   Hỗ trợ huấn luyện viên phân tích chiến thuật, quỹ đạo chuyền/sút bóng.
*   **Trải nghiệm người xem truyền hình:** Vẽ vệt chuyển động bóng thời gian thực, nâng cao trải nghiệm thị giác cho khán giả.

---

## SLIDE 3: PHÁT BIỂU BÀI TOÁN (PROBLEM STATEMENT)
*   **Đầu vào (Input):** Video/Stream trận đấu thể thao từ một góc quay cố định hoặc di động (Broadcast camera).
*   **Đầu ra (Output):** Tọa độ Bounding Box của quả bóng ở mỗi frame kèm ID duy nhất (Ball ID) và đường quỹ đạo chuyển động liên tục.
*   **Các thách thức chính trong thực tế:**
    1.  **Vật thể cực nhỏ (Small Object):** Bóng chiếm tỷ lệ diện tích rất nhỏ (< 1%) trên toàn khung hình, dễ mất thông tin ở layer sâu.
    2.  **Mờ do chuyển động nhanh (Motion Blur):** Vận tốc bóng bay cực lớn khiến ảnh bị nhòe, mất hình dạng tròn đặc trưng.
    3.  **Che khuất (Occlusion):** Bóng bị che bởi cầu thủ hoặc dụng cụ thi đấu làm đứt quãng quỹ đạo tracking.

---

## SLIDE 4: TỔNG QUAN HƯỚNG TIẾP CẬN ĐỀ XUẤT (METHODOLOGY)
*   **Sơ đồ khối hệ thống (2-Pass Pipeline):**
    ```
    [Video Input] ──> [Pass 1: Slicing (SAHI) + YOLOv8s] 
                           │
                           └──> [BYTETracker (High/Low Conf)]
                                  │
                                  ▼
    [Video Output] <── [Pass 2: Visualizer] <── [Track Merging & Interpolation]
    ```
*   **Triết lý cốt lõi:** Kết hợp sức mạnh nhận diện vật thể nhỏ của **SAHI**, khả năng duy trì vết mờ nhòe của **ByteTrack**, và khôi phục quỹ đạo đứt quãng của **Nội suy (Interpolation) & Gộp vết (Track Merging)**.

---

## SLIDE 5: NHẬN DIỆN VẬT THỂ VỚI YOLOv8s
*   **Lựa chọn mô hình:** YOLOv8s (Medium/Small-size detector) cân bằng tốt nhất giữa tốc độ xử lý thời gian thực và độ chính xác (mAP).
*   **Hạn chế của YOLO chuẩn:**
    *   Các layer tích chập sâu (deep layers như P5) làm giảm độ phân giải không gian $\rightarrow$ Các vật thể cực nhỏ như quả bóng bị biến mất trên feature map.
*   **Giải pháp:** Tích hợp bộ tiền xử lý suy luận cắt lát **SAHI**.

---

## SLIDE 6: SAHI - GIẢI QUYẾT BÀI TOÁN VẬT THỂ NHỎ
*   **Cơ chế hoạt động:**
    1.  **Cắt lát ảnh (Slicing):** Chia khung hình Full-HD thành các ô nhỏ kích thước cố định $640 \times 640$ pixel.
    2.  **Độ chồng chập (Overlap):** Thiết lập tỷ lệ trùng lặp `overlap = 0.2` giữa các ô cắt để tránh mất vật thể nằm ở biên đường cắt.
    3.  **Suy luận cục bộ:** Chạy YOLOv8s trên từng ô cắt lát nhỏ để giữ nguyên độ phân giải của quả bóng.
    4.  **Hợp nhất kết quả (Merging):** Áp dụng Non-Maximum Merging (NMM) để gom các bounding box trên toàn khung hình gốc.

---

## SLIDE 7: THEO DÕI VẾT VỚI BYTETRACK (CUSTOM)
*   **Triết lý ByteTrack:** Không bỏ qua các bounding box có độ tin cậy thấp (Low confidence).
*   **Ghép cặp 2 tầng (Two-stage Data Association):**
    *   **Tầng 1:** So khớp các track đang active với nhóm Detection có tự tin cao (`score >= 0.45`).
    *   **Tầng 2:** So khớp các track chưa được ghép cặp ở Tầng 1 với nhóm Detection có tự tin thấp (`0.15 <= score < 0.45`).
*   **Ý nghĩa:** Tầng 2 giúp bắt lại quả bóng khi nó di chuyển với tốc độ cực đại và bị nhòe (Motion Blur) làm score giảm sâu.

---

## SLIDE 8: BỘ LỌC KALMAN FILTER TRONG TRACKING BÓNG
*   **Mô hình trạng thái chuyển động:** Lọc Kalman 7 chiều:
    $$x = [x_c, y_c, s, r, v_{xc}, v_{yc}, v_s]^T$$
    *(Trong đó: $x_c, y_c$ là tâm box, $s$ là diện tích, $r$ là tỷ lệ khung hình, các biến $v$ là vận tốc tương ứng)*.
*   **Đặc thù đối tượng quả bóng:**
    *   Quả bóng có hình dạng tròn, tỷ lệ aspect ratio $r$ gần như không đổi ($r \approx 1$).
    *   Khống chế giá trị $s, r$ luôn dương trong quá trình Kalman dự đoán để ngăn lỗi căn bậc hai NaN (`ValueError`).

---

## SLIDE 9: GIẢI QUYẾT OCCLUSION BẰNG NỘI SUY TUYẾN TÍNH
*   **Vấn đề:** Khi bóng bị che khuất hoàn toàn sau lưng cầu thủ, detector không thể phát hiện $\rightarrow$ Quỹ đạo bị đứt đoạn.
*   **Giải pháp: Nội suy tuyến tính (Linear Interpolation) offline:**
    *   Nếu track bị mất tích trong khoảng $\Delta t \le max\_gap$ (15-20 frame) rồi xuất hiện lại.
    *   Tự động tính toán tọa độ trung gian giữa điểm mất dấu ($t_1$) và điểm tìm lại ($t_2$):
        $$Box(t_{mid}) = (1 - \alpha) \cdot Box(t_1) + \alpha \cdot Box(t_2)$$
*   **Kết quả:** Quỹ đạo chuyển động của bóng liên tục, không bị đứt quãng.

---

## SLIDE 10: CHỐNG ID SWITCH BẰNG TRACK MERGING (GỘP VẾT)
*   **Vấn đề:** Khi bóng bị che khuất quá lâu, ByteTrack xóa ID cũ và gán một ID mới khi bóng xuất hiện lại, gây ra lỗi **ID Switch**.
*   **Giải pháp Gộp vết (Track Merging) đề xuất:**
    *   Sắp xếp các vết tracking theo thời gian bắt đầu.
    *   Nếu Vết B bắt đầu ngay sau khi Vết A kết thúc trong khoảng thời gian $\le max\_gap$.
    *   Gộp toàn bộ lịch sử vết B vào vết A, đổi tên ID của vết B thành ID của vết A.
*   **Kết quả:** Duy trì duy nhất 1 ID cho quả bóng xuyên suốt video trận đấu.

---

## SLIDE 11: MODULE TRỰC QUAN HÓA (VISUALIZATION)
*   **Đặc điểm giao diện hiển thị:**
    1.  **Hộp giới hạn (Bounding Box):** Màu cam neon nổi bật kèm nhãn ID bóng.
    2.  **Đường quỹ đạo (Motion Trails):** Vẽ vệt chuyển động kết nối các vị trí cũ của bóng. Vệt vẽ dạng gradient mờ dần về phía cuối đuôi để thể hiện hướng di chuyển.
    3.  **Bảng thông số kính mờ (Glassmorphism Panel):** Hiển thị thời gian thực về số frame xử lý, FPS, số track active và số frame bóng được nội suy khôi phục thành công.

---

## SLIDE 12: THIẾT LẬP THỰC NGHIỆM (EXPERIMENTAL SETUP)
*   **Tập dữ liệu:** Sports Ball Tracking Dataset (1,200 ảnh độ phân giải Full HD 1080p).
    *   *Phân chia:* 840 ảnh Train (70%), 360 ảnh Test/Val (30%).
    *   *Thành phần nhãn:* YOLO format `[class_id, x_center, y_center, width, height]` (lớp `sports ball`).
*   **Cấu hình Huấn luyện YOLOv8s:**
    *   **Epochs:** 50 epochs (SGD optimizer, lr=0.01, momentum=0.937, weight decay=0.0005).
    *   **Batch size:** 16 | Kích thước ảnh: $640\times640$.
    *   **Augmentation:** Mosaic, Mixup, Random Perspective để tăng tính tổng quát.
*   **Môi trường thực thi:** CPU Intel i7-12700H, RAM 16GB, GPU NVIDIA RTX 3060 Laptop, CUDA 11.8.

---

## SLIDE 13: KẾT QUẢ THỰC NGHIỆM ĐỊNH LƯỢNG (QUANTITATIVE RESULTS)
*   **So sánh nhận diện bóng nhỏ (mAP):**
    *   YOLOv8s Chuẩn (Baseline): mAP@0.5 = **76.4%** | mAP@0.5:0.95 = **42.3%**
    *   YOLOv8s + SAHI (Đề xuất): mAP@0.5 = **88.7%** | mAP@0.5:0.95 = **54.8%** (+12.3% mAP@0.5)
*   **So sánh hiệu năng Tracking (MOTA, IDF1, IDSW) trên video test (936 frames):**

| Phương pháp | MOTA (%) | IDF1 (%) | ID Switches (IDSW) | Tốc độ (FPS) |
| :--- | :---: | :---: | :---: | :---: |
| YOLOv8s + Deep SORT | 62.4% | 65.2% | 52 | **28.4** |
| YOLOv8s + ByteTrack | 68.2% | 70.5% | 38 | 25.1 |
| YOLOv8s + SAHI + ByteTrack | 78.6% | 80.1% | 15 | 8.3 |
| **Đề xuất (SAHI + ByteTrack + Interp. & Merging)** | **82.5%** | **84.6%** | **4** | 7.9 |

*   *Nhận xét:* Sự kết hợp SAHI giúp tăng mAP đối với bóng kích thước nhỏ. Thuật toán Track Merging giúp giảm thiểu số lượng ID Switches xuống mức tối đa.

---

## SLIDE 14: PHÂN TÍCH ĐỊNH TÍNH VÀ DEMO (QUALITATIVE DEMO)
*   *Trực quan hóa kết quả chạy trên video demo thực tế:*
    *   Hộp bounding box bám sát bóng trong cả các pha sút mạnh (vận tốc lớn, mờ nhòe).
    *   Đường trail vẽ mượt mà kể cả khi bóng bay xuyên qua đám đông cầu thủ tranh chấp (che khuất hoàn toàn nhờ nội suy).
*   **[Trình chiếu Video Demo thực nghiệm tại đây]**

---

## SLIDE 15: HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN
*   **Hạn chế hiện tại:**
    *   Tốc độ xử lý của SAHI bị chậm do cơ chế cắt lát ảnh liên tục (chưa đạt tốc độ realtime thực sự trên CPU).
    *   Đôi khi bị bắt nhầm các vật thể tròn nhỏ màu trắng khác trên sân (như tất cầu thủ, hoặc logo quảng cáo).
*   **Hướng phát triển tương lai:**
    *   Ứng dụng cơ chế Slicing động (Dynamic Slicing): Chỉ cắt lát vùng xung quanh vị trí dự báo tiếp theo của bóng.
    *   Huấn luyện YOLOv8s với độ phân giải lớn hơn ($1280 \times 1280$) để loại bỏ hoàn toàn SAHI ở pha suy luận giúp đạt tốc độ realtime.

---

## SLIDE 16: KẾT LUẬN (CONCLUSION)
*   Hệ thống đề xuất đã giải quyết thành công bài toán theo dõi bóng trong thể thao bằng cách giải quyết 3 thách thức: Vật thể nhỏ (bằng SAHI), mờ nhòe (bằng ByteTrack liên kết 2 tầng), và che khuất/nhảy ID (bằng Nội suy và Gộp vết).
*   Mã nguồn được thiết kế theo dạng module hóa, dễ dàng tích hợp và mở rộng cho nhiều môn thể thao khác như tennis, bóng rổ, bóng bàn.

---

## SLIDE 17: HỎI & ĐÁP (Q&A)
*   **Lời cảm ơn:** Chân thành cảm ơn Thầy/Cô và các bạn đã chú ý lắng nghe!
*   **Hỏi & Đáp:** Nhóm xin nhận các câu hỏi và đóng góp ý kiến từ Hội đồng phản biện.
