import os
import cv2
import argparse
import numpy as np
from detect_sahi import SahiYoloDetector
from track_bytetrack import BYTETracker, interpolate_tracks
from visualize import Visualizer

def run_sports_ball_pipeline(input_video_path, output_video_path, model_path='yolov8s.pt', 
                               track_thresh=0.45, det_thresh=0.15, max_gap=15, 
                               trail_length=30, device='cpu', max_frames=None, ball_class=32, no_panel=False):
    """
    Quy trình phát hiện và theo dõi bóng thể thao hoàn chỉnh:
    SAHI + YOLOv8 -> ByteTrack -> Interpolation -> Visualization.
    """
    if not os.path.exists(input_video_path):
        print(f"[ERROR] Không tìm thấy video đầu vào tại: {input_video_path}")
        return

    # Khởi tạo các module
    detector = SahiYoloDetector(model_path=model_path, confidence_threshold=det_thresh, device=device)
    tracker = BYTETracker(track_thresh=track_thresh, det_thresh=det_thresh, track_buffer=30)
    visualizer = Visualizer(trail_length=trail_length)

    # Mở video đầu vào
    cap = cv2.VideoCapture(input_video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    total_output_frames = min(total_frames, max_frames) if max_frames is not None else total_frames
    print(f"[INFO] Bắt đầu xử lý video: {input_video_path}")
    print(f"  - Kích thước: {width}x{height} | FPS: {fps} | Tổng số frame cần xử lý: {total_output_frames}")

    # ==========================================
    # PASS 1: DETECTION & TRACKING
    # ==========================================
    print("\n--- [PASS 1] Bắt đầu Detection & Tracking ---")
    frame_idx = 0
    raw_tracks_history = {}  # {track_id: {frame_idx: [x1, y1, x2, y2]}}
    active_tracks_per_frame = {}  # {frame_idx: [track_objects]}
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        frame_idx += 1
        if max_frames is not None and frame_idx > max_frames:
            break
        
        # 1. Phát hiện đối tượng bằng SAHI + YOLOv8
        detections = detector.detect_frame(frame)
        
        # Lọc chỉ lấy lớp đối tượng mong muốn (mặc định class 32 là sports ball trên COCO)
        if len(detections) > 0:
            detections = detections[detections[:, 5] == ball_class]

        # 2. Cập nhật ByteTrack
        active_tracks = tracker.update(detections)
        active_tracks_per_frame[frame_idx] = active_tracks
        
        # 3. Ghi nhận lịch sử tọa độ của từng track
        for track in active_tracks:
            track_id = track.track_id
            if track_id not in raw_tracks_history:
                raw_tracks_history[track_id] = {}
            raw_tracks_history[track_id][frame_idx] = track.tlbr.tolist()

        if frame_idx % 20 == 0 or frame_idx == total_output_frames:
            print(f"  - Đang xử lý: Frame {frame_idx}/{total_output_frames} ({frame_idx/total_output_frames*100:.1f}%) | Số track active: {len(active_tracks)}")

    cap.release()

    # ==========================================
    # INTERPOLATION (NỘI SUY)
    # ==========================================
    print("\n--- [NỘI SUY] Khôi phục quỹ đạo bóng bị mất ---")
    interpolated_tracks_history = interpolate_tracks(raw_tracks_history, max_gap=max_gap)
    
    # Tính toán số lượng frame được khôi phục nhờ nội suy
    total_raw_points = sum(len(f) for f in raw_tracks_history.values())
    total_interp_points = sum(len(f) for f in interpolated_tracks_history.values())
    recovered = total_interp_points - total_raw_points
    print(f"  - Số tọa độ thô: {total_raw_points}")
    print(f"  - Số tọa độ sau nội suy: {total_interp_points}")
    print(f"  - Số điểm bóng được khôi phục thành công: {recovered}")

    # ==========================================
    # PASS 2: VISUALIZATION & OUTPUT
    # ==========================================
    print("\n--- [PASS 2] Vẽ quỹ đạo & Xuất Video ---")
    cap = cv2.VideoCapture(input_video_path)
    
    # Cấu hình video writer đầu ra
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))
    
    frame_idx = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        frame_idx += 1
        if max_frames is not None and frame_idx > max_frames:
            break
        
        # Lấy danh sách các track active tại frame này
        active_tracks = active_tracks_per_frame.get(frame_idx, [])
        
        # Vẽ các dự đoán, bboxes và đường quỹ đạo (motion trails)
        frame = visualizer.draw_predictions(
            frame=frame,
            active_tracks=active_tracks,
            frame_id=frame_idx,
            all_interpolated_history=interpolated_tracks_history
        )
        
        # Vẽ panel điều khiển/thông tin hệ thống
        if not no_panel:
            stats = {
                "Frame": f"{frame_idx}/{total_output_frames}",
                "FPS": fps,
                "Active Tracks": len(active_tracks),
                "Recovered Frames": recovered
            }
            visualizer.draw_glass_panel(frame, stats=stats)
        
        # Ghi frame vào video đầu ra
        out.write(frame)

        if frame_idx % 20 == 0 or frame_idx == total_output_frames:
            print(f"  - Đang ghi video: Frame {frame_idx}/{total_output_frames} ({frame_idx/total_output_frames*100:.1f}%)")

    cap.release()
    out.release()
    print(f"\n[SUCCESS] Hoàn tất pipeline! Video kết quả lưu tại: {output_video_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chạy Pipeline phát hiện và theo dõi bóng thể thao")
    parser.add_argument('--input', type=str, required=True, help='Đường dẫn video đầu vào')
    parser.add_argument('--output', type=str, default='output.mp4', help='Đường dẫn video kết quả')
    parser.add_argument('--model', type=str, default='yolov8s.pt', help='Đường dẫn weights YOLOv8')
    parser.add_argument('--track_thresh', type=float, default=0.45, help='Ngưỡng tracking ByteTrack')
    parser.add_argument('--det_thresh', type=float, default=0.15, help='Ngưỡng phát hiện tối thiểu')
    parser.add_argument('--max_gap', type=int, default=15, help='Số frame tối đa để nội suy khi bị mất dấu')
    parser.add_argument('--trail', type=int, default=30, help='Độ dài đường quỹ đạo (số frame)')
    parser.add_argument('--device', type=str, default='cpu', help='Thiết bị xử lý: cpu hoặc cuda')
    parser.add_argument('--max_frames', type=int, default=None, help='Số lượng frame tối đa cần xử lý')
    parser.add_argument('--ball_class', type=int, default=32, help='Class ID của quả bóng (32: COCO sports ball, 0: Custom model)')
    parser.add_argument('--no_panel', action='store_true', help='Tắt bảng thông tin hệ thống ở góc trái màn hình')

    args = parser.parse_args()
    
    run_sports_ball_pipeline(
        input_video_path=args.input,
        output_video_path=args.output,
        model_path=args.model,
        track_thresh=args.track_thresh,
        det_thresh=args.det_thresh,
        max_gap=args.max_gap,
        trail_length=args.trail,
        device=args.device,
        max_frames=args.max_frames,
        ball_class=args.ball_class,
        no_panel=args.no_panel
    )
