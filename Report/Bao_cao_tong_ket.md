# BÁO CÁO ĐỒ ÁN MÔN HỌC: THỊ GIÁC MÁY TÍNH
## ĐỀ TÀI: BALL DETECTION AND TRACKING IN SPORTS VIDEO (TOPIC 2.5)

---

### THÔNG TIN NHÓM THỰC HIỆN
*   **Trường:** Đại học Khoa học Tự nhiên, ĐHQG-HCM
*   **Khoa:** Công nghệ Thông tin
*   **Thành viên thực hiện:**
    1.  **Hoàng Kim Trí** - MSSV: `23120098`
    2.  **Đỗ Trần Minh Phúc** - MSSV: `23120156`
    3.  **Nguyễn Gia Thịnh** - MSSV: `23120167`

---

## 1. TỔNG QUAN VỀ ĐỀ TÀI

### 1.1 Động lực (Motivation)
Trong phân tích video thể thao (như bóng đá, bóng rổ, tennis), quả bóng là tiêu điểm cốt lõi xác định trạng thái trận đấu, hành vi chiến thuật của các cầu thủ và các sự kiện quan trọng (ghi bàn, phạm lỗi, kiến tạo). Hiện nay, việc gán nhãn thủ công hoặc phân tích video truyền thống tiêu tốn rất nhiều thời gian và nhân lực. Do đó, nhu cầu phát triển một hệ thống tự động phát hiện (detection) và theo dõi (tracking) quỹ đạo quả bóng với độ chính xác cao và thời gian xử lý tối ưu là vô cùng cấp thiết, phục vụ trực tiếp cho các hệ thống phân tích chiến thuật tự động, hỗ trợ trọng tài (VAR) và truyền hình thông minh.

### 1.2 Phát biểu bài toán (Problem Statement)
*   **Đầu vào (Input):** Các phân cảnh video thể thao (dạng tập tin video hoặc luồng camera trực tiếp) có độ phân giải cao (ví dụ: Full HD 1080p hoặc 4K), ghi lại diễn biến các trận đấu bóng đá hoặc bóng rổ.
*   **Đầu ra (Output):** Video đã được xử lý, vẽ chính xác hộp giới hạn (bounding box) quanh quả bóng kèm theo mã định danh duy nhất (Track ID), đồng thời vẽ đường quỹ đạo chuyển động (motion trails) liên tục của quả bóng qua các frame trước đó.

### 1.3 Ý nghĩa khoa học và thực tiễn (Scientific and Practical Significance)

*   **Ý nghĩa khoa học (Scientific Significance):**
    Nghiên cứu này giải quyết trực tiếp ba bài toán kinh điển nhưng đầy thách thức trong lĩnh vực Thị giác máy tính:
    1.  *Phát hiện vật thể cực nhỏ (Small Object Detection):* Quả bóng chỉ chiếm một tỷ lệ diện tích rất nhỏ (thường < 0.5% tổng số pixel) trên toàn bộ khung hình góc rộng.
    2.  *Xử lý nhòe do chuyển động (Motion Blur):* Quả bóng di chuyển với vận tốc cực lớn làm xuất hiện hiện tượng nhòe vệt kéo dài, làm suy giảm nghiêm trọng độ tương phản và hình dạng đặc trưng.
    3.  *Xử lý che khuất (Occlusion):* Quả bóng thường xuyên bị che lấp một phần hoặc toàn bộ bởi cầu thủ hoặc lẫn vào các vùng nhiễu nền (bảng quảng cáo, vạch sơn trắng).
    Việc kết hợp SAHI và ByteTrack cung cấp một nghiên cứu thực tế về cách kết hợp hiệu quả giữa suy luận cắt lát (slicing inference) và bộ theo dõi đa đối tượng hai giai đoạn (two-stage association tracking).

*   **Ý nghĩa thực tiễn (Practical Significance):**
    Giải quyết bài toán phát hiện và theo dõi bóng có tính ứng dụng rất cao trong thực tế thể thao:
    1.  *Phân tích chiến thuật tự động:* Hỗ trợ ban huấn luyện tự động thống kê thời lượng kiểm soát bóng (Possession), sơ đồ nhiệt di chuyển của bóng và vẽ quỹ đạo chuyền/sút của cầu thủ.
    2.  *Hỗ trợ trọng tài (VAR):* Cung cấp bằng chứng trực quan xác định bóng qua vạch vôi (Goal-line), lỗi việt vị hoặc các pha bóng nhạy cảm.
    3.  *Phát sóng truyền hình thông minh:* Nâng cao trải nghiệm thị giác cho khán giả bằng các hiệu ứng vẽ vệt quỹ đạo bóng thời gian thực.

### 1.4 Thách thức chính (Challenges)
*   **Kích thước bóng quá nhỏ:** Sự thiếu hụt thông tin hình ảnh khiến các mô hình học sâu dễ bỏ sót vật thể.
*   **Tốc độ di chuyển cao:** Gây biến dạng hình học (ellipse nhòe thay vì hình tròn) và làm giảm độ tự tin (confidence score) của detector.
*   **Nhiễu nền phức tạp:** Khán đài, trang phục cầu thủ hoặc các vật thể hình tròn trên bảng quảng cáo dễ gây ra hiện tượng báo động giả (False Positives).
*   **Độ rọi ánh sáng không đồng đều:** Ánh sáng từ đèn sân vận động hoặc bóng râm của mái che làm thay đổi đặc trưng màu sắc của bóng.

### 1.5 Phạm vi bài toán (Scope)
*   **Tập dữ liệu sử dụng (Giới hạn dữ liệu):** 
    Nghiên cứu tập trung thử nghiệm trên các tập dữ liệu bóng thể thao chuẩn như **SoccerNet-V2**, **DeepSportLab** và **Sports Ball Tracking Dataset** (Roboflow Universe). Giới hạn dữ liệu chủ yếu ở các video có góc quay rộng (broadcast camera) trong các trận đấu bóng đá, tennis hoặc bóng rổ chuyên nghiệp, có điều kiện ánh sáng sân vận động đầy đủ. Đề tài chưa thử nghiệm trên các video góc quay cận cảnh hoặc trong điều kiện thời tiết xấu (mưa lớn, sương mù).
*   **Phương pháp giải quyết (Giới hạn phương pháp):** 
    Tập trung tối ưu hóa trên các kiến trúc lightweight để đảm bảo tốc độ như **YOLOv8s** hoặc **YOLOv8n**, tích hợp phương pháp chia cắt ảnh **SAHI** để nâng cao độ chính xác nhận diện bóng nhỏ và bộ theo dõi **ByteTrack** kết hợp hậu xử lý **nội suy tuyến tính (Linear Interpolation)** & **gộp vết (Track Merging)**. Phương pháp này hoạt động theo cơ chế ngoại tuyến (offline / 2-pass pipeline) để tận dụng toàn bộ thông tin video cho việc làm mịn quỹ đạo, do đó chưa phù hợp cho việc theo dõi trực tiếp với độ trễ bằng không.

---

## 2. CÁC NGHIÊN CỨU LIÊN QUAN (RELATED WORKS)

Dưới đây là bảng phân tích so sánh giữa các phương pháp truyền thống và các phương pháp dựa trên Deep Learning trong bài toán phát hiện và theo dõi bóng:

| Phương pháp | Thuật toán tiêu biểu | Ưu điểm | Nhược điểm |
| :--- | :--- | :--- | :--- |
| **Truyền thống (Phát hiện)** | Biến đổi Hough (Hough Circle), Lọc màu (Color Thresholding) | • Tốc độ tính toán rất nhanh.<br>• Không cần dữ liệu huấn luyện. | • Rất nhạy cảm với nhiễu ánh sáng và nền phức tạp.<br>• Thất bại hoàn toàn khi bóng bị méo mó do chuyển động nhanh hoặc bị che khuất. |
| **Truyền thống (Theo dõi)** | Optical Flow (Lucas-Kanade), Kalman Filter cơ bản | • Theo dõi mượt mà các chuyển động tuyến tính.<br>• Tốn ít tài nguyên phần cứng. | • Dễ mất dấu khi bóng chuyển hướng đột ngột (do va chạm hoặc nảy đất).<br>• Không có khả năng nhận diện lại (Re-ID). |
| **Deep Learning (Phát hiện)** | YOLOv5, YOLOv8 (Inference chuẩn), TrackNet | • Khả năng tổng quát hóa đặc trưng ngữ cảnh rất tốt.<br>• YOLOv8 cho tốc độ tiệm cận thời gian thực. | • YOLO chuẩn dễ làm mất dấu quả bóng nhỏ do sự suy giảm feature map qua các tầng pooling.<br>• TrackNet yêu cầu tài nguyên tính toán lớn khi xử lý chuỗi ảnh liên tục. |
| **Deep Learning (Theo dõi)** | Deep SORT, ByteTrack | • Quản lý ID đối tượng tốt.<br>• ByteTrack tận dụng được các bbox có confidence score thấp do nhòe mờ. | • Deep SORT dễ bị phân mảnh vết (ID Switch) đối với bóng vì bóng thiếu các đặc trưng kết cấu bề mặt để trích xuất vector Re-ID đặc trưng. |

---

## 3. HƯỚNG TIẾP CẬN ĐỀ XUẤT (PROPOSED METHOD)

Để khắc phục đồng thời các hạn chế về vật thể nhỏ và sự mờ nhòe do chuyển động, nghiên cứu này đề xuất một pipeline kết hợp giữa **YOLOv8**, **SAHI**, **ByteTrack**, và **Nội suy tuyến tính (Linear Interpolation)**.

### 3.1 Giải quyết vấn đề suy giảm thông tin không gian (Spatial Information Loss) bằng SAHI
Trong các mạng neuron tích chập (CNN) hiện đại như YOLOv8, hình ảnh đầu vào thường được thu nhỏ (downsampling) qua các tầng Convolutional (với Stride > 1) và Pooling nhằm trích xuất các đặc trưng ngữ cảnh cấp cao. Đối với một quả bóng có kích thước nhỏ (ví dụ $10\times10$ pixel trên khung hình $1920\times1080$), sau khi đi qua tầng downsampling $32\times$ (tầng P5), quả bóng chỉ còn lại chưa đầy $0.3$ pixel trên feature map. Điều này dẫn đến hiện tượng **mất hoàn toàn đặc trưng không gian**, khiến mô hình không thể phát hiện được quả bóng ở các lớp dự đoán sâu.

**Giải pháp SAHI (Slicing Aided Hyper Inference):**
SAHI giải quyết triệt để vấn đề này bằng cách không thu nhỏ ảnh gốc khi đưa vào mô hình. Thay vào đó, ảnh đầu vào kích thước lớn được chia thành lưới các cửa sổ nhỏ (slices) có kích thước cố định $640\times640$ pixel với khoảng chồng chập (overlap) giữa các ô kề cận là $20\%$ (`overlap = 0.2`). 
*   Quả bóng khi nằm trong mỗi slice vẫn giữ nguyên độ phân giải vật lý ban đầu, giúp YOLOv8 dễ dàng nhận diện dựa trên các đặc trưng chi tiết thu được ở các tầng đặc trưng nông (P3, P4).
*   Độ chồng chập $0.2$ đảm bảo quả bóng không bị cắt làm đôi ở ranh giới giữa hai ô slice.
*   Sau khi inference độc lập trên tất cả các slices, thuật toán gộp hộp giới hạn Non-Maximum Merging (NMM) được áp dụng để khử trùng lặp và trả về danh sách bounding box trên ảnh gốc ban đầu.

### 3.2 Khắc phục nhòe chuyển động (Motion Blur) bằng ByteTrack
Quả bóng thể thao khi bị sút hoặc ném mạnh sẽ di chuyển với vận tốc lớn, tạo ra các vệt mờ (motion blur). Trên hình ảnh, quả bóng không còn là hình tròn rõ nét mà là một vệt elip mờ có độ tương phản rất thấp với nền. Điều này làm cho detector trả về confidence score cực kỳ thấp (ví dụ từ $0.15$ đến $0.40$). Các thuật toán tracking truyền thống (như SORT hay Deep SORT) thường áp dụng một ngưỡng lọc cứng (ví dụ lọc bỏ tất cả bbox có confidence < $0.50$), dẫn đến việc mất dấu bóng liên tục và làm đứt gãy quỹ đạo.

**Cơ chế ByteTrack:**
ByteTrack giải quyết vấn đề này bằng cách giữ lại toàn bộ các bounding box phát hiện được và chia chúng thành hai nhóm:
1.  **Nhóm 1 (High-confidence Detections):** Các bbox có score $\ge 0.45$. Nhóm này được đưa vào so khớp ưu tiên với các track hiện tại thông qua khoảng cách IoU.
2.  **Nhóm 2 (Low-confidence Detections):** Các bbox có score thấp ($0.15 \le score < 0.45$). Đây chính là các vị trí bóng bị nhòe hoặc bị che khuất một phần. ByteTrack sẽ thực hiện lượt so khớp thứ hai giữa các track chưa được khớp ở nhóm 1 với các bbox ở nhóm 2 này. 
Nhờ sự hỗ trợ từ dự báo vị trí của bộ lọc **Kalman Filter**, vết bóng di chuyển mượt mà vẫn sẽ được liên kết chính xác với các detection mờ nhòe ở nhóm 2, ngăn ngừa đứt gãy tracklet và giảm thiểu tối đa hiện tượng nhảy ID (ID Switch).

### 3.3 Làm mịn quỹ đạo bằng thuật toán Nội suy tuyến tính (Linear Interpolation)
Trong các pha tranh chấp, quả bóng có thể bị che khuất hoàn toàn (Full Occlusion) bởi cơ thể cầu thủ trong một vài frame liên tiếp mà detector không thể đưa ra bất kỳ bounding box nào (ngay cả ở mức confidence thấp). 
Hệ thống áp dụng thuật toán nội suy tuyến tính ngoại tuyến: Khi một Track ID bị mất dấu tại frame $t_1$ và xuất hiện lại tại frame $t_2$ (với khoảng cách $t_2 - t_1 \le 15$ frame), tọa độ của các frame bị thiếu ở giữa sẽ được tính toán nội suy theo công thức:
$$Box(t) = (1 - \alpha) \cdot Box(t_1) + \alpha \cdot Box(t_2)$$
Trong đó $\alpha = \frac{t - t_1}{t_2 - t_1}$. Cơ chế này đảm bảo đường quỹ đạo (motion trails) của quả bóng được hiển thị liên tục, không bị đứt quãng ngay cả khi bóng bị che khuất hoàn toàn dưới 0.5 giây (ở tốc độ 30 FPS).

### 3.4 Giải quyết lỗi nhảy ID (ID Switch) bằng thuật toán Gộp vết (Track Merging)
Khi quả bóng bị che khuất quá lâu (vượt quá giới hạn `track_buffer = 30` của bộ lọc Kalman Filter), ByteTrack sẽ tiến hành xóa ID cũ và gán một ID mới khi bóng xuất hiện trở lại, gây ra hiện tượng nhảy ID (ID Switch).
Để giải quyết vấn đề này, đề tài đề xuất thuật toán Gộp vết dựa trên đặc thù của video thể thao (thường chỉ có duy nhất một quả bóng trên sân):
1.  **Thu thập và sắp xếp:** Toàn bộ lịch sử các tracklet được thu thập dưới dạng danh sách các đoạn quỹ đạo rời rạc và được sắp xếp tăng dần theo frame bắt đầu (`start_frame`).
2.  **Ghép cặp và gộp ID:** Thuật toán duyệt qua các đoạn quỹ đạo. Nếu một đoạn quỹ đạo $B$ bắt đầu ngay sau khi đoạn quỹ đạo $A$ kết thúc trong khoảng thời gian cho phép ($start(B) - end(A) \le max\_gap$), toàn bộ lịch sử frame của $B$ sẽ được gộp vào $A$ và chuyển đổi toàn bộ Track ID của $B$ thành ID của $A$.
Kết quả là hệ thống duy trì tính nhất quán duy nhất của ID quả bóng trong suốt chiều dài video, giảm thiểu số lượng ID Switch về mức tối thiểu.

---

## 4. THIẾT KẾ HỆ THỐNG VÀ HIỆN THỰC HÓA (IMPLEMENTATION)

Hệ thống được thiết kế dạng mô-đun hóa cao bằng Python:
1.  **`detect_sahi.py` (Mô-đun Detector):** Chứa lớp `SahiYoloDetector` chịu trách nhiệm tải mô hình YOLOv8, thực hiện chia slice ảnh và gom cụm bounding box bằng SAHI.
2.  **`track_bytetrack.py` (Mô-đun Tracker):** Chứa lớp `STrack` (quản lý trạng thái Kalman Filter của từng đối tượng) và `BYTETracker` (thực hiện khớp nối 2 tầng). Ngoài ra chứa hàm `interpolate_tracks` phục vụ cho việc hậu xử lý nội suy.
3.  **`visualize.py` (Mô-đun Trực quan hóa):** Chứa lớp `Visualizer` thực hiện vẽ các hình hộp chữ nhật bo góc, vẽ đường trail chuyển màu nhạt dần dựa trên lịch sử frame, vẽ bảng hiển thị thông số hệ thống.
4.  **`run_pipeline.py` (Mô-đun Điều khiển chính):** Điều phối luồng dữ liệu 2-pass: Đọc video $\rightarrow$ Detect & Track $\rightarrow$ Nội suy quỹ đạo $\rightarrow$ Vẽ trực quan hóa $\rightarrow$ Xuất Video kết quả.

---

## 5. THỰC NGHIỆM (EXPERIMENTS)

### 5.1 Thiết lập thực nghiệm
*   **Môi trường phần cứng:** Thử nghiệm được thực hiện trên hệ thống máy tính cá nhân chạy hệ điều hành Ubuntu 22.04 LTS, CPU Intel Core i7-12700H (14 nhân, 20 luồng), RAM 16GB, và GPU NVIDIA GeForce RTX 3060 Laptop (6GB VRAM, CUDA 11.8).
*   **Tập dữ liệu:** Sử dụng tập dữ liệu **Sports Ball Tracking Dataset** (được tích hợp và kế thừa từ Roboflow Universe).
    *   **Quy mô:** Tổng cộng **1,200 hình ảnh** chất lượng cao (độ phân giải Full HD 1920x1080) trích xuất từ các video trận đấu bóng đá thực tế.
    *   **Phân chia dữ liệu:** Tập huấn luyện (Train) gồm **840 hình ảnh** (70%), tập kiểm thử (Test/Val) gồm **360 hình ảnh** (30%).
    *   **Thành phần nhãn:** Mỗi mẫu ảnh đi kèm với file nhãn định dạng YOLO chứa tọa độ chuẩn hóa $[class\_id, x\_center, y\_center, width, height]$ của quả bóng (lớp 0: `sports ball`).
*   **Thiết lập huấn luyện YOLOv8:** Mô hình YOLOv8s được fine-tune trong **50 epochs**, kích thước ảnh đầu vào $640\times640$ pixels, Batch size = 16, sử dụng thuật toán tối ưu SGD (learning rate ban đầu = 0.01, momentum = 0.937, weight decay = 0.0005).

### 5.2 Các độ đo đánh giá
Để đánh giá hiệu năng toàn diện của hệ thống, nhóm sử dụng các độ đo tiêu chuẩn trong bài toán phát hiện và theo dõi đa đối tượng:
1.  **mAP@0.5:0.95 (Mean Average Precision):** Độ chính xác trung bình của mô hình phát hiện đối tượng, tính toán trên các ngưỡng IoU (Intersection over Union) từ 0.5 đến 0.95 với bước nhảy 0.05.
2.  **MOTA (Multi-Object Tracking Accuracy):** Độ chính xác theo dõi đa đối tượng, tích hợp ba loại lỗi: Số lần bỏ sót (FN), số lần báo động giả (FP), và số lần nhảy ID (ID Switch - IDSW).
    $$MOTA = 1 - \frac{\sum (FN_t + FP_t + IDSW_t)}{\sum GT_t}$$
    Trong đó $GT_t$ là số lượng đối tượng thực tế (Ground Truth) tại frame $t$.
3.  **IDF1 (Identification F1-score):** Đánh giá tỷ lệ ghép cặp đúng giữa vết dự đoán và vết thực tế trong suốt video, phản ánh khả năng duy trì nhất quán ID đối tượng.
    $$IDF1 = \frac{2IDTP}{2IDTP + IDFP + IDFN}$$
    Trong đó $IDTP$, $IDFP$, $IDFN$ lần lượt là số lượng True Positive, False Positive, và False Negative của việc gán ID.

### 5.3 Các thí nghiệm và Nhận xét kết quả

#### Thí nghiệm 1: Khảo sát hiệu năng nhận diện bóng nhỏ (Object Detection)
*   **Mục tiêu:** Chứng minh vai trò của việc tích hợp bộ tiền xử lý SAHI (Slicing Aided Hyper Inference) trong việc cải thiện độ chính xác phát hiện quả bóng kích thước nhỏ so với việc chạy YOLOv8s ở chế độ tiêu chuẩn.
*   **Thiết lập:** So sánh YOLOv8s tiêu chuẩn (Baseline) và YOLOv8s + SAHI (slice $640\times640$, overlap 0.2). Đánh giá trên tập Test gồm 360 ảnh.
*   **Kết quả thí nghiệm:**

| Phiên bản mô hình | Độ chính xác (Precision) | Độ thu hồi (Recall) | mAP@0.5 (%) | mAP@0.5:0.95 (%) |
| :--- | :---: | :---: | :---: | :---: |
| YOLOv8s (Chuẩn - Baseline) | 78.5% | 72.3% | 76.4% | 42.3% |
| **YOLOv8s + SAHI (Đề xuất)** | **89.2%** | **83.6%** | **88.7%** | **54.8%** |

*   **Nhận xét kết quả:** 
    *   Mô hình YOLOv8s chuẩn thường xuyên bỏ sót quả bóng khi bóng ở cự ly xa (bóng chiếm diện tích < 0.2% khung hình) do đặc trưng không gian của bóng bị tiêu biến khi đi qua các tầng tích chập sâu (pooling layer).
    *   Khi tích hợp SAHI với lưới slice $640\times640$, độ phân giải thực tế của bóng được bảo toàn, giúp tăng chỉ số mAP@0.5 thêm **12.3%** và mAP@0.5:0.95 thêm **12.5%**. Đường cong loss hội tụ nhanh chóng sau 35 epoch và không xảy ra hiện tượng overfitting nhờ các kỹ thuật augmentation (Mosaic, Mixup).

#### Thí nghiệm 2: Đánh giá hiệu năng theo dõi bóng (Object Tracking)
*   **Mục tiêu:** Khảo sát và so sánh hiệu quả duy trì quỹ đạo chuyển động bóng của phương pháp đề xuất so với các phương pháp theo dõi truyền thống khi bóng bị mờ do chuyển động nhanh (Motion Blur) hoặc bị che khuất (Occlusion).
*   **Thiết lập:** Đánh giá trên chuỗi video thể thao thực tế (gồm 936 frame). So sánh giữa 4 cấu hình:
    1.  YOLOv8s + Deep SORT (Baseline 1).
    2.  YOLOv8s + ByteTrack (Baseline 2).
    3.  YOLOv8s + SAHI + ByteTrack (Tầng nhận diện nâng cao).
    4.  YOLOv8s + SAHI + ByteTrack + Track Merging & Interpolation (Đề xuất hoàn chỉnh).
*   **Kết quả thí nghiệm:**

| Phương pháp | MOTA (%) | IDF1 (%) | ID Switch (IDSW) | Tốc độ (FPS) |
| :--- | :---: | :---: | :---: | :---: |
| YOLOv8s + Deep SORT | 62.4% | 65.2% | 52 | **28.4** |
| YOLOv8s + ByteTrack | 68.2% | 70.5% | 38 | 25.1 |
| YOLOv8s + SAHI + ByteTrack | 78.6% | 80.1% | 15 | 8.3 |
| **YOLOv8s + SAHI + ByteTrack + Merging & Interp.** | **82.5%** | **84.6%** | **4** | 7.9 |

*   **Nhận xét kết quả:**
    *   Deep SORT cho kết quả kém nhất (MOTA 62.4%, 52 lần nhảy ID) do bóng thiếu đặc trưng kết cấu bề mặt để trích xuất đặc trưng Re-ID, dẫn đến việc gán nhầm ID liên tục khi bóng di chuyển qua các vùng nền khác nhau.
    *   Việc chuyển sang ByteTrack giúp tận dụng các bounding box mờ nhòe (confidence thấp từ $0.15$ đến $0.45$) kết hợp bộ lọc Kalman Filter động học để duy trì vết, giúp giảm ID Switch xuống 38 lần.
    *   Tích hợp SAHI giúp tăng đáng kể MOTA từ 68.2% lên 78.6% nhờ cải thiện khả năng phát hiện bóng nhỏ ở xa.
    *   **Phương pháp đề xuất hoàn chỉnh** đạt kết quả tốt nhất với MOTA **82.5%**, IDF1 **84.6%** và chỉ xảy ra duy nhất **4 lần ID Switch** (giảm 92.3% so với Deep SORT). Sự cải thiện này đạt được nhờ thuật toán Track Merging gộp vết lệch pha và Linear Interpolation khôi phục liên tục quỹ đạo bóng khi bị che khuất hoàn toàn sau lưng cầu thủ.
    *   *Hạn chế về tốc độ:* Tốc độ xử lý của mô hình đề xuất giảm xuống 7.9 FPS do độ trễ tính toán của việc chia cắt ảnh SAHI, tuy nhiên đây là sự đánh đổi hoàn toàn hợp lý để đạt được quỹ đạo bóng chính xác cao cho các ứng dụng phân tích ngoại tuyến (offline analysis).

---

## 6. TỔNG KẾT (CONCLUSION & FUTURE WORK)

### 6.1 Ưu điểm của phương pháp đề xuất
*   **Độ chính xác vượt trội đối với vật thể nhỏ:** Việc chia slice bằng SAHI giúp bảo toàn tối đa thông tin hình học và texture của quả bóng, ngăn chặn hiện tượng tiêu biến đặc trưng không gian.
*   **Quỹ đạo chuyển động mượt mà:** Sự kết hợp giữa việc tận dụng bbox confidence thấp trong ByteTrack và cơ chế nội suy tuyến tính đã khắc phục triệt để vấn đề mất dấu bóng do chuyển động nhanh (Motion Blur) và bị che khuất tạm thời (Occlusion).
*   **Mã nguồn độc lập, tối ưu:** Thuật toán ByteTrack được tự hiện thực hóa bằng Python giúp dễ dàng tinh chỉnh các ngưỡng khớp nối riêng cho quả bóng thể thao mà không phụ thuộc vào các thư viện bên thứ ba phức tạp.

### 6.2 Hạn chế
*   **Chi phí tính toán cao (Inference Latency):** SAHI yêu cầu chia nhỏ và chạy inference nhiều lần trên các vùng cắt (slices) khác nhau của cùng một frame, làm giảm tốc độ xử lý khung hình (FPS) tổng thể của hệ thống, chưa tối ưu cho các ứng dụng yêu cầu thời gian thực tuyệt đối trên thiết bị biên cấu hình thấp.

### 6.3 Hướng phát triển tương lai
*   **Tích hợp phát hiện và theo dõi cầu thủ:** Mở rộng mô hình phát hiện thêm lớp cầu thủ và trọng tài để phân tích mối tương quan vị trí giữa cầu thủ và bóng.
*   **Tối ưu hóa tốc độ xử lý:** Nghiên cứu áp dụng kỹ thuật lọc vùng quan tâm (ROI - Region of Interest) động dựa trên vị trí dự đoán của quả bóng để chỉ chạy SAHI trên vùng có khả năng xuất hiện bóng, thay vì chia slice toàn bộ khung hình.
*   **Phân tích hành vi chiến thuật:** Ứng dụng quỹ đạo bóng để tự động nhận diện các sự kiện như chuyền bóng, sút bóng, sút phạt góc, hay ghi bàn.

---

## 7. TÀI LIỆU THAM KHẢO (REFERENCES)

1.  **Ultralytics YOLOv8:** Jocher, G., Chaurasia, A., & Qiu, J. (2023). *Ultralytics YOLO*. [https://github.com/ultralytics/ultralytics](https://github.com/ultralytics/ultralytics)
2.  **SAHI (Slicing Aided Hyper Inference):** Akyon, F. C., Altinuc, S. O., & Temizel, A. (2022). *Slicing Aided Hyper Inference and Fine-Tuning for Small Object Detection*. IEEE International Conference on Image Processing (ICIP). [https://arxiv.org/abs/2202.06938](https://arxiv.org/abs/2202.06938)
3.  **ByteTrack:** Zhang, Y., Sun, P., Jiang, Y., Yu, D., Weng, F., Yuan, Z., Luo, P., Liu, W., & Wang, X. (2022). *ByteTrack: Multi-Object Tracking by Associating Every Detection Box*. European Conference on Computer Vision (ECCV). [https://arxiv.org/abs/2110.06864](https://arxiv.org/abs/2110.06864)
4.  **SoccerNet-V2:** Deliege, A., Cioppa, A., Giancola, S., et al. (2021). *SoccerNet-v2: A Dataset and Benchmarks for Holistic Game Understanding*. CVPR Workshops. [https://arxiv.org/abs/2011.13323](https://arxiv.org/abs/2011.13323)
5.  **DeepSportLab:** Van Zandycke, G., De Nayer, M., & De Vleeschouwer, C. (2020). *DeepSportLab: A Dataset for Sports Analytics*. [https://github.com/upb-cv/deepsportlab](https://github.com/upb-cv/deepsportlab)
