import os
import cv2
import numpy as np
from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction

class SahiYoloDetector:
    """
    Module phát hiện vật thể nhỏ (quả bóng) sử dụng YOLOv8 tích hợp SAHI (Slicing Aided Hyper Inference).
    Chia nhỏ ảnh/frame thành các slice kích thước 640x640, overlap 0.2 để tăng độ chính xác phát hiện.
    """
    def __init__(self, model_path='yolov8s.pt', confidence_threshold=0.15, device='cpu'):
        """
        Khởi tạo mô hình YOLOv8 kết hợp SAHI.
        
        Args:
            model_path (str): Đường dẫn tới file trọng số của YOLOv8 (.pt).
            confidence_threshold (float): Ngưỡng tin cậy tối thiểu để giữ lại detection.
            device (str): Thiết bị chạy mô hình ('cpu', 'cuda', 'cuda:0', v.v.).
        """
        print(f"[INFO] Đang khởi tạo YOLOv8 + SAHI model từ: {model_path} trên thiết bị: {device}")
        self.confidence_threshold = confidence_threshold
        
        # Load mô hình YOLOv8 qua lớp AutoDetectionModel của SAHI
        self.detection_model = AutoDetectionModel.from_pretrained(
            model_type='yolov8',
            model_path=model_path,
            confidence_threshold=self.confidence_threshold,
            device=device
        )

    def detect_frame(self, frame, slice_width=640, slice_height=640, overlap_ratio=0.2):
        """
        Thực hiện inference sử dụng SAHI cho một frame hình ảnh đơn lẻ.
        
        Args:
            frame (np.ndarray): Frame ảnh dạng BGR (đọc bằng OpenCV).
            slice_width (int): Chiều rộng của mỗi ô slice. Mặc định 640.
            slice_height (int): Chiều cao của mỗi ô slice. Mặc định 640.
            overlap_ratio (float): Tỷ lệ chồng chập giữa các slice lân cận. Mặc định 0.2.
            
        Returns:
            detections (list): Danh sách các bboxes phát hiện được dưới dạng [x1, y1, x2, y2, confidence, class_id]
        """
        # SAHI yêu cầu ảnh đầu vào dạng RGB (OpenCV mặc định đọc BGR)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Thực hiện Slicing Inference
        result = get_sliced_prediction(
            image=frame_rgb,
            detection_model=self.detection_model,
            slice_width=slice_width,
            slice_height=slice_height,
            overlap_width_ratio=overlap_ratio,
            overlap_height_ratio=overlap_ratio,
            verbose=0 # Tắt in log chi tiết của SAHI để chạy mượt mà hơn
        )
        
        detections = []
        # Duyệt qua các đối tượng dự đoán được
        for object_prediction in result.object_prediction_list:
            bbox = object_prediction.bbox
            x1, y1, x2, y2 = bbox.minx, bbox.miny, bbox.maxx, bbox.maxy
            confidence = object_prediction.score.value
            class_id = object_prediction.category.id
            
            # Chỉ lọc lấy lớp quả bóng (nếu là tập dataset custom, thường lớp bóng là class 0, 
            # hoặc trong COCO class của sports ball là 32)
            # Ở đây lưu lại tất cả để tracker lọc hoặc tự tùy chỉnh
            detections.append([x1, y1, x2, y2, confidence, class_id])
            
        return np.array(detections) if len(detections) > 0 else np.empty((0, 6))

if __name__ == "__main__":
    # Test nhanh module SahiYoloDetector với ảnh giả lập
    print("--- Chạy thử nghiệm module detect_sahi.py ---")
    detector = SahiYoloDetector(model_path='yolov8n.pt', confidence_threshold=0.1, device='cpu')
    
    # Tạo một ảnh đen ngẫu nhiên đại diện cho frame video
    dummy_frame = np.zeros((1080, 1920, 3), dtype=np.uint8)
    # Vẽ một hình tròn nhỏ màu trắng đại diện cho quả bóng
    cv2.circle(dummy_frame, (960, 540), 15, (255, 255, 255), -1)
    
    # Phát hiện
    detections = detector.detect_frame(dummy_frame)
    print(f"Số lượng đối tượng phát hiện được: {len(detections)}")
    for det in detections:
        print(f"Bbox: {det[:4]}, Confidence: {det[4]:.4f}, Class: {int(det[5])}")
