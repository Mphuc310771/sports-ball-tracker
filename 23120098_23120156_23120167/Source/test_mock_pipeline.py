import os
import cv2
import numpy as np
from track_bytetrack import BYTETracker, interpolate_tracks
from visualize import Visualizer

def create_synthetic_video(video_path, width=1280, height=720, total_frames=120):
    """
    Tạo video giả lập sân cỏ bóng đá với một quả bóng di chuyển theo đường parabol.
    """
    fps = 30
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(video_path, fourcc, fps, (width, height))
    
    # Định nghĩa quỹ đạo Parabol thực tế của quả bóng
    # x chạy từ 100 đến 1180
    x_coords = np.linspace(100, width - 100, total_frames)
    # y = a*(x - h)^2 + k
    h_param = width / 2
    k_param = 150  # Điểm cực tiểu (đỉnh parabol hướng lên trên màn hình)
    a_param = (height - 200 - k_param) / (h_param - 100)**2
    y_coords = a_param * (x_coords - h_param)**2 + k_param
    
    ball_radius = 12
    
    print("[INFO] Đang sinh video giả lập sân cỏ...")
    for i in range(total_frames):
        # Tạo nền màu xanh cỏ sân vận động
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        frame[:] = (34, 139, 34)  # Forest Green BGR
        
        # Vẽ các vạch kẻ sân màu trắng
        cv2.line(frame, (width // 2, 0), (width // 2, height), (255, 255, 255), 3)
        cv2.circle(frame, (width // 2, height // 2), 100, (255, 255, 255), 3)
        
        cx, cy = int(x_coords[i]), int(y_coords[i])
        
        # Vẽ quả bóng đá (trắng đen xen kẽ)
        cv2.circle(frame, (cx, cy), ball_radius, (255, 255, 255), -1)
        cv2.circle(frame, (cx, cy), ball_radius, (0, 0, 0), 1)
        # Các đường vân bóng đá
        for angle in range(0, 360, 72):
            rad = np.radians(angle)
            ex = int(cx + ball_radius * np.cos(rad))
            ey = int(cy + ball_radius * np.sin(rad))
            cv2.line(frame, (cx, cy), (ex, ey), (0, 0, 0), 1)
            
        out.write(frame)
        
    out.release()
    print(f"[INFO] Đã tạo video giả lập tại: {video_path}")
    return x_coords, y_coords

def generate_mock_detections(x_coords, y_coords, total_frames, ball_radius=12):
    """
    Sinh các bounding boxes giả lập từ detector có lỗi và nhiễu:
    - Thêm nhiễu Gauss vào tọa độ.
    - Ở frame 45 đến 60: Bóng bị che khuất (Occlusion) -> Không có detection nào.
    - Ở frame 80 đến 90: Bóng bay rất nhanh bị mờ (Motion Blur) -> Confidence score giảm xuống thấp (0.25).
    """
    mock_detections_history = {}
    
    for i in range(total_frames):
        frame_idx = i + 1
        
        # 1. Giả lập bóng bị che khuất hoàn toàn (Occlusion) từ frame 45 đến 60
        if 45 <= frame_idx <= 60:
            mock_detections_history[frame_idx] = np.empty((0, 6))
            continue
            
        cx, cy = x_coords[i], y_coords[i]
        
        # Thêm nhiễu Gauss nhỏ mô phỏng sai số của bounding box
        cx_noisy = cx + np.random.normal(0, 1.5)
        cy_noisy = cy + np.random.normal(0, 1.5)
        
        # Tọa độ bounding box [x1, y1, x2, y2]
        x1 = cx_noisy - ball_radius - 2
        y1 = cy_noisy - ball_radius - 2
        x2 = cx_noisy + ball_radius + 2
        y2 = cy_noisy + ball_radius + 2
        
        # 2. Giả lập bóng chuyển động nhanh bị nhòe mờ (Motion Blur) từ frame 80 đến 90
        if 80 <= frame_idx <= 90:
            confidence = float(np.random.uniform(0.20, 0.35))  # Low confidence
        else:
            confidence = float(np.random.uniform(0.75, 0.92))  # High confidence
            
        class_id = 0 # Lớp bóng
        
        # Thêm 1-2 bounding box nhiễu ngẫu nhiên ở nền để test khả năng lọc của Tracker
        dets = [[x1, y1, x2, y2, confidence, class_id]]
        if np.random.rand() > 0.85:
            # Bbox nhiễu ngẫu nhiên trên sân cỏ
            noise_x = np.random.uniform(100, 1100)
            noise_y = np.random.uniform(100, 600)
            dets.append([noise_x, noise_y, noise_x + 15, noise_y + 15, 0.22, 0])
            
        mock_detections_history[frame_idx] = np.array(dets)
        
    return mock_detections_history

def run_mock_test():
    """
    Chạy toàn bộ pipeline kiểm thử giả lập.
    """
    video_in = "synthetic_input.mp4"
    video_out = "synthetic_output.mp4"
    total_frames = 120
    
    # 1. Tạo video giả lập
    x_coords, y_coords = create_synthetic_video(video_in, total_frames=total_frames)
    
    # 2. Tạo dữ liệu Mock Detections
    mock_detections = generate_mock_detections(x_coords, y_coords, total_frames)
    
    # 3. Khởi tạo Tracker và Visualizer
    tracker = BYTETracker(track_thresh=0.45, det_thresh=0.15, match_thresh=0.8, track_buffer=30)
    visualizer = Visualizer(trail_length=30)
    
    # ==========================================
    # PASS 1: Đọc Detections và chạy ByteTrack
    # ==========================================
    print("\n--- [PASS 1] Đang chạy ByteTrack trên dữ liệu mô phỏng ---")
    raw_tracks_history = {}
    active_tracks_per_frame = {}
    
    for frame_idx in range(1, total_frames + 1):
        detections = mock_detections[frame_idx]
        
        # Cập nhật tracker với các bbox của frame hiện tại
        active_tracks = tracker.update(detections)
        active_tracks_per_frame[frame_idx] = active_tracks
        
        # Lưu lịch sử
        for track in active_tracks:
            track_id = track.track_id
            if track_id not in raw_tracks_history:
                raw_tracks_history[track_id] = {}
            raw_tracks_history[track_id][frame_idx] = track.tlbr.tolist()
            
    # ==========================================
    # INTERPOLATION: Nội suy khôi phục dữ liệu
    # ==========================================
    print("\n--- [NỘI SUY] Đang nội suy tuyến tính các frame bị mất dấu ---")
    interpolated_tracks_history = interpolate_tracks(raw_tracks_history, max_gap=20)
    
    # Thống kê hiệu quả
    for track_id in raw_tracks_history.keys():
        raw_count = len(raw_tracks_history[track_id])
        if track_id in interpolated_tracks_history:
            interp_count = len(interpolated_tracks_history[track_id])
            recovered = interp_count - raw_count
            print(f"  * Bóng ID {track_id}:")
            print(f"    - Số frame phát hiện thô: {raw_count} / {total_frames}")
            print(f"    - Số frame sau nội suy: {interp_count} / {total_frames}")
            print(f"    - Số điểm được khôi phục (gồm các frame mất dấu và gộp ID): {recovered}")
        else:
            print(f"  * Bóng ID {track_id}: Đã được gộp thành công vào ID chính để tránh ID Switch.")
        
    # ==========================================
    # PASS 2: Vẽ Trực quan hóa & Xuất Video
    # ==========================================
    print("\n--- [PASS 2] Đang ghi video kết quả trực quan hóa ---")
    cap = cv2.VideoCapture(video_in)
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(video_out, fourcc, fps, (width, height))
    
    frame_idx = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame_idx += 1
        
        active_tracks = active_tracks_per_frame.get(frame_idx, [])
        
        # Trực quan hóa
        frame = visualizer.draw_predictions(
            frame=frame,
            active_tracks=active_tracks,
            frame_id=frame_idx,
            all_interpolated_history=interpolated_tracks_history
        )
        
        # Hiển thị panel kính mờ
        stats = {
            "Frame": f"{frame_idx}/{total_frames}",
            "Tracker": "BYTETracker",
            "Interpolation": "Active (Linear)",
            "System status": "OK"
        }
        visualizer.draw_glass_panel(frame, stats=stats)
        
        out.write(frame)
        
    cap.release()
    out.release()
    print(f"\n[SUCCESS] Pipeline kiểm thử hoàn tất! Video đầu ra: {video_out}")
    
    # Dọn dẹp video thô giả lập để tránh rác workspace
    if os.path.exists(video_in):
        os.remove(video_in)

if __name__ == "__main__":
    run_mock_test()
