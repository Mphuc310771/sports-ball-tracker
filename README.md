# Sports Ball Detection and Tracking in Sports Video (Topic 2.5)

---

## 📌 Introduction

This repository contains the source code, final report, and presentation slides for the Computer Vision course project at **University of Science, VNU-HCM (HCMUS)**.

The project proposes a robust, modular two-pass pipeline for **detecting and tracking fast-moving sports balls** (such as footballs, tennis balls, and basketballs) in broadcast sports videos. 

### 🚀 Core Pipeline Architecture
```
[Video Input] ──> [Pass 1: Slicing (SAHI) + YOLOv8s] 
                       │
                       └──> [BYTETracker (Two-Stage Association)]
                              │
                              ▼
[Video Output] <── [Pass 2: Visualizer] <── [Track Merging & Linear Interpolation]
```

---

## ✨ Key Features

*   **Small Object Detection:** Integrated **SAHI (Slicing Aided Hyper Inference)** with **YOLOv8s** to preserve spatial resolution, achieving a **+12.3% mAP@0.5** improvement on small objects compared to standard YOLOv8 inference.
*   **Motion Blur Association:** Modified **ByteTrack** to utilize low-confidence detections ($0.15 \le score < 0.45$) dynamically coupled with a Kalman Filter, maintaining tracklets even when the ball is blurred from high velocities.
*   **Occlusion Recovery:** Implemented offline **Linear Interpolation** and a domain-specific **Track Merging** algorithm to reconnect disjointed tracks, successfully reducing **ID Switches from 52 down to 4** during heavy player-ball interactions.
*   **Premium Visualizer:** Renders adaptive bounding boxes, smooth motion trails (with gradient transparency), and a semi-transparent **Glassmorphism HUD panel** displaying real-time FPS, frame counts, active tracks, and recovered frames.

---

## 📂 Project Structure

The project is structured according to the official course submission requirements:

```
23120098_23120156_23120167/
├── Source/                   # Complete Python implementation
│   ├── detect_sahi.py        # SAHI + YOLOv8s wrapper
│   ├── track_bytetrack.py    # Custom BYTETracker & post-processing
│   ├── visualize.py          # Glassmorphism HUD & trail visualization
│   ├── run_pipeline.py       # Main pipeline entrypoint
│   ├── train.py              # Custom model training script
│   ├── test_mock_pipeline.py # Simulation script for quick testing
│   └── requirements.txt      # Project dependencies
├── Report/
│   └── Bao_cao_tong_ket.md   # Detailed final report (Markdown)
├── Presentation/
│   └── Slide_thuyet_trinh.md # Presentation slides draft
└── Demo/
    ├── clip_demo.mp4         # Football tracking demo output
    └── clip_demo_tennis.mp4  # Tennis tracking demo output
```

---

## 🛠️ Installation & Setup

### Prerequisites
*   Python 3.8 or higher
*   PIP Package Manager

### Installation
Clone this repository and install dependencies:
```bash
git clone https://github.com/Mphuc310771/sports-ball-tracker.git
cd sports-ball-tracker
pip install -r 23120098_23120156_23120167/Source/requirements.txt
```

---

## ⚡ Quick Start & Verification

### 1. Chạy Thử Nghiệm Giả Lập (Simulation Test)
Chúng tôi cung cấp script giả lập chuyển động parabol của bóng để test nhanh toàn bộ pipeline (nối vết, gộp ID và nội suy khi bị che khuất) mà không cần GPU hay video thật:
```bash
python 23120098_23120156_23120167/Source/test_mock_pipeline.py
```
*Kết quả sẽ xuất ra file `synthetic_output.mp4` với panel HUD hiển thị các chỉ số quỹ đạo bám vết.*

### 2. Chạy Demo Trên Video Thật (Dùng Model Tự Huấn Luyện - Đề Xuất)
Chúng tôi đã thực hiện tự động sinh dữ liệu cỏ/bóng giả lập và huấn luyện mô hình YOLOv8s custom thành công đạt **mAP@0.5 = 97.8%** (lưu tại file trọng số `best.pt` trong thư mục nộp bài).
Để chạy bám vết bằng mô hình custom đã train (lớp quả bóng là Class 0):
```bash
python 23120098_23120156_23120167/Source/run_pipeline.py --input Demo/demo_input.mp4 --output Demo/output_custom.mp4 --model 23120098_23120156_23120167/Source/best.pt --ball_class 0
```

### 3. Chạy Với Model Pre-trained Mặc Định (Lớp COCO - Sports Ball)
Nếu muốn chạy trực tiếp bằng model mặc định của YOLOv8s (lớp quả bóng trên COCO là Class 32):
```bash
python 23120098_23120156_23120167/Source/run_pipeline.py --input Demo/demo_input.mp4 --output Demo/output_pretrained.mp4 --model yolov8s.pt --ball_class 32
```

---

## 🔧 Cập Nhật Cải Tiến & Sửa Lỗi Hệ Thống (Mới Nhất)
Chúng tôi đã sửa đổi và tối ưu hóa sâu quy trình xử lý của nhóm:

1. **Sửa lỗi tích lũy ma trận nhiễu $Q$ trong Kalman Filter (`track_bytetrack.py`):**
   * *Vấn đề:* Khi bóng bị mất dấu (`Lost`), ma trận $Q$ bị nhân dồn liên tục làm bộ lọc mất khả năng khử nhiễu động học khi tìm lại được vết bóng.
   * *Giải pháp:* Tăng tạm thời $Q$ trong lúc predict khi mất dấu và khôi phục giá trị gốc ngay sau khi kết thúc dự báo.
2. **Thêm ràng buộc khoảng cách không gian khi Gộp Vết (`track_bytetrack.py`):**
   * *Vấn đề:* Thuật toán cũ chỉ check khoảng cách frame để gộp vết, dễ gộp sai các vết bóng giả (nhiễu nền) ở rất xa bóng thật.
   * *Giải pháp:* Bổ sung kiểm tra khoảng cách Euclidean giữa điểm kết thúc vết cũ và bắt đầu vết mới ($\le 300.0$ pixel mới cho phép gộp).
3. **Tối ưu hóa tốc độ ghi video bằng Local Blending (`visualize.py`):**
   * *Vấn đề:* Việc copy toàn bộ frame ảnh Full HD để vẽ HUD và từng phân đoạn motion trail gây nghẽn CPU cực kỳ nặng (~7 FPS).
   * *Giải pháp:* Chỉ crop phân vùng nhỏ chứa HUD panel và vùng bao quanh trail bóng để blend màu cục bộ, giảm dung lượng RAM sao chép từ 180MB xuống dưới 2MB, giúp render video nhanh vượt trội.

---

## 📊 Experimental Highlights

Đánh giá chi tiết hiệu năng trên tập dữ liệu **Sports Ball Tracking Dataset** (1,200 hình ảnh Full HD):

*   **Detection mAP@0.5:** YOLOv8s (Baseline) `76.4%` vs. **YOLOv8s + SAHI (Ours)** `88.7%`
*   **Tracking Accuracy (MOTA):** YOLOv8s + DeepSORT `62.4%` vs. **Ours (Complete Pipeline)** `82.5%`
*   **ID Switches:** DeepSORT `52` vs. **Ours** `4`

---

## 👥 Group Members (Class: CV-TH)

1.  **Hoàng Kim Trí** - MSSV: `23120098`
2.  **Đỗ Trần Minh Phúc** - MSSV: `23120156`
3.  **Nguyễn Gia Thịnh** - MSSV: `23120167`
