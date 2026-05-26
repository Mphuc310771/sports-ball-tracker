import cv2
import numpy as np

class Visualizer:
    """
    Module hỗ trợ trực quan hóa kết quả phát hiện và theo dõi quả bóng.
    Vẽ bounding boxes, nhãn ID, và đường quỹ đạo (motion trails) của quả bóng.
    """
    def __init__(self, trail_length=30, bbox_color=(0, 165, 255), trail_color=(0, 255, 255)):
        """
        Args:
            trail_length (int): Số lượng frame lịch sử tối đa dùng để vẽ đường quỹ đạo.
            bbox_color (tuple): Màu sắc BGR của bounding box (mặc định: màu cam neon).
            trail_color (tuple): Màu sắc BGR của đường quỹ đạo (mặc định: màu vàng neon).
        """
        self.trail_length = trail_length
        self.bbox_color = bbox_color
        self.trail_color = trail_color

    def draw_glass_panel(self, frame, title="SPORTS BALL TRACKING SYSTEM", stats=None):
        """
        Vẽ một panel bán trong suốt (Glassmorphism style) hiển thị thông tin hệ thống.
        Tự động co giãn kích thước panel theo độ phân giải video.
        """
        h, w, _ = frame.shape
        
        # Tự động co giãn kích thước panel
        panel_w = int(w * 0.3)  # Chiếm tối đa 30% chiều rộng màn hình
        panel_w = max(180, min(panel_w, 320))  # Thu gọn chiều rộng giới hạn [180, 320]
        
        num_stats = len(stats) if stats else 0
        panel_h = 30 + 18 * (num_stats + 1)
        
        # Tạo lớp overlay bán trong suốt
        overlay = frame.copy()
        cv2.rectangle(overlay, (15, 15), (15 + panel_w, 15 + panel_h), (30, 30, 30), -1)
        
        # Thêm viền mỏng sáng màu cho panel
        cv2.rectangle(overlay, (15, 15), (15 + panel_w, 15 + panel_h), (100, 100, 100), 1)
        
        # Trộn overlay vào frame gốc
        alpha = 0.5
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
        
        # Font size tỷ lệ theo độ rộng panel
        font_scale_title = max(0.35, panel_w / 600.0)
        font_scale_body = max(0.3, panel_w / 800.0)
        
        # Vẽ thông tin chữ lên panel
        cv2.putText(frame, title, (25, 32), cv2.FONT_HERSHEY_SIMPLEX, font_scale_title, (255, 255, 255), 1 if panel_w < 250 else 2, cv2.LINE_AA)
        
        if stats:
            y_offset = 50
            for key, val in stats.items():
                text = f"{key}: {val}"
                cv2.putText(frame, text, (25, y_offset), cv2.FONT_HERSHEY_SIMPLEX, font_scale_body, (220, 220, 220), 1, cv2.LINE_AA)
                y_offset += 18

    def draw_predictions(self, frame, active_tracks, frame_id, all_interpolated_history=None):
        """
        Vẽ bounding boxes và đường quỹ đạo (motion trails) của tất cả các tracks đang hoạt động.
        
        Args:
            frame (np.ndarray): Frame ảnh hiện tại.
            active_tracks (list): Danh sách các đối tượng STrack đang được theo dõi ở frame hiện tại.
            frame_id (int): Chỉ số frame hiện tại.
            all_interpolated_history (dict): Lịch sử vị trí đầy đủ sau khi nội suy để vẽ trail đầy đủ hơn.
        """
        for track in active_tracks:
            track_id = track.track_id
            
            # Lấy tọa độ bounding box hiện tại [x1, y1, x2, y2]
            # Nếu có dữ liệu đã nội suy thì ưu tiên lấy từ lịch sử nội suy
            if all_interpolated_history and track_id in all_interpolated_history and frame_id in all_interpolated_history[track_id]:
                x1, y1, x2, y2 = all_interpolated_history[track_id][frame_id]
            else:
                x1, y1, x2, y2 = track.tlbr
                
            x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
            
            # --- 1. Vẽ Bounding Box tinh tế (bo góc hoặc viền mỏng kèm góc nổi bật) ---
            # Vẽ hình chữ nhật mờ
            cv2.rectangle(frame, (x1, y1), (x2, y2), self.bbox_color, 2, cv2.LINE_AA)
            
            # Vẽ nhãn ID quả bóng
            label = f"Ball ID:{track_id}"
            (w_l, h_l), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.4, 1)
            cv2.rectangle(frame, (x1, y1 - h_l - 6), (x1 + w_l + 6, y1), self.bbox_color, -1)
            cv2.putText(frame, label, (x1 + 3, y1 - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)
            
            # --- 2. Vẽ Đường quỹ đạo (Motion Trail) ---
            # Trích xuất tâm của quả bóng trong các frame trước đó
            points = []
            
            # Ưu tiên lấy từ lịch sử đầy đủ đã nội suy để đường đi không bị đứt đoạn
            history_source = all_interpolated_history[track_id] if (all_interpolated_history and track_id in all_interpolated_history) else track.history
            
            # Lấy các frame trong khoảng [frame_id - trail_length, frame_id]
            start_f = max(1, frame_id - self.trail_length)
            for f in range(start_f, frame_id + 1):
                if f in history_source:
                    box = history_source[f]
                    cx = int((box[0] + box[2]) / 2)
                    cy = int((box[1] + box[3]) / 2)
                    points.append((cx, cy))
            
            # Vẽ đường nối các tâm có độ mờ nhạt dần
            num_points = len(points)
            if num_points > 1:
                for i in range(1, num_points):
                    pt1 = points[i - 1]
                    pt2 = points[i]
                    
                    # Tính toán độ dày và độ mờ dựa trên vị trí thời gian (điểm cũ mờ hơn)
                    alpha = float(i) / num_points
                    thickness = int(1 + 3 * alpha)
                    
                    # Tạo màu sắc nhạt dần bằng alpha blending
                    overlay = frame.copy()
                    cv2.line(overlay, pt1, pt2, self.trail_color, thickness, cv2.LINE_AA)
                    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
                    
                    # Vẽ điểm tròn nhỏ tại các nút
                    if i == num_points - 1:
                        # Điểm hiện tại vẽ to hơn để nhấn mạnh đầu quỹ đạo
                        cv2.circle(frame, pt2, 4, self.trail_color, -1)
                    else:
                        cv2.circle(frame, pt2, 2, self.trail_color, -1)
                        
        return frame
