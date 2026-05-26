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

We provide a synthetic simulation script to quickly test the entire tracking pipeline without needing large video assets or a GPU:

```bash
python3 23120098_23120156_23120167/Source/test_mock_pipeline.py
```

*This script will generate a synthetic video of a sports ball moving in a parabolic trajectory, simulate detection noise, occlusion, and motion blur, and produce a visualized output `synthetic_output.mp4` with motion trails and HUD metrics.*

### Running on custom videos
```bash
python3 23120098_23120156_23120167/Source/run_pipeline.py --input path/to/input.mp4 --output path/to/output.mp4 --device cpu
```

---

## 📊 Experimental Highlights

Detailed evaluation performed on the **Sports Ball Tracking Dataset** (1,200 Full HD images):

*   **Detection mAP@0.5:** YOLOv8s (Baseline) `76.4%` vs. **YOLOv8s + SAHI (Ours)** `88.7%`
*   **Tracking Accuracy (MOTA):** YOLOv8s + DeepSORT `62.4%` vs. **Ours (Complete Pipeline)** `82.5%`
*   **ID Switches:** DeepSORT `52` vs. **Ours** `4`

---

## 👥 Group Members (Class: CV-TH)

1.  **Hoàng Kim Trí** - MSSV: `23120098`
2.  **Đỗ Trần Minh Phúc** - MSSV: `23120156`
3.  **Nguyễn Gia Thịnh** - MSSV: `23120167`
