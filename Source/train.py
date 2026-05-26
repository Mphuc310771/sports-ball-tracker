import os
import argparse
from ultralytics import YOLO

def train_yolov8(dataset_yaml, model_type='yolov8s.pt', epochs=100, batch_size=16, img_size=640, device='cpu'):
    """
    Huấn luyện mô hình YOLOv8 trên tập dữ liệu tùy chỉnh.
    
    Args:
        dataset_yaml (str): Đường dẫn đến file yaml cấu hình tập dữ liệu (dataset.yaml).
        model_type (str): Phiên bản model YOLOv8 (yolov8n.pt hoặc yolov8s.pt).
        epochs (int): Số lượng epoch huấn luyện.
        batch_size (int): Batch size.
        img_size (int): Kích thước ảnh đầu vào.
        device (str): Thiết bị huấn luyện ('cpu', 'cuda', hoặc danh sách GPU '0,1').
    """
    print(f"[INFO] Bắt đầu huấn luyện YOLOv8 sử dụng cấu hình:")
    print(f"  - Tập dữ liệu: {dataset_yaml}")
    print(f"  - Phiên bản mô hình gốc: {model_type}")
    print(f"  - Số Epochs: {epochs}")
    print(f"  - Batch Size: {batch_size}")
    print(f"  - Kích thước ảnh: {img_size}")
    print(f"  - Thiết bị: {device}")
    
    # Load mô hình pre-trained từ COCO để chuyển giao học tập (Transfer Learning)
    model = YOLO(model_type)
    
    # Bắt đầu huấn luyện
    results = model.train(
        data=dataset_yaml,
        epochs=epochs,
        batch=batch_size,
        imgsz=img_size,
        device=device,
        workers=4,
        save=True,
        project='runs/train',
        name='ball_detection_yolov8',
        exist_ok=True
    )
    
    print("[INFO] Quá trình huấn luyện hoàn tất!")
    print(f"[INFO] Trọng số tốt nhất được lưu tại: runs/train/ball_detection_yolov8/weights/best.pt")
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Huấn luyện YOLOv8 phát hiện bóng thể thao")
    parser.add_argument('--data', type=str, default='dataset.yaml', help='Đường dẫn file dataset.yaml')
    parser.add_argument('--model', type=str, default='yolov8s.pt', help='yolov8n.pt hoặc yolov8s.pt')
    parser.add_argument('--epochs', type=int, default=50, help='Số epoch huấn luyện')
    parser.add_argument('--batch', type=int, default=16, help='Batch size')
    parser.add_argument('--imgsz', type=int, default=640, help='Kích thước ảnh')
    parser.add_argument('--device', type=str, default='cpu', help='Thiết bị huấn luyện: cpu hoặc cuda/0')
    
    args = parser.parse_args()
    
    # Tạo một file dataset.yaml mẫu nếu chưa tồn tại
    if not os.path.exists(args.data) and args.data == 'dataset.yaml':
        with open(args.data, 'w', encoding='utf-8') as f:
            f.write("""# File cấu hình dataset mẫu cho Ball Detection
path: ../data  # Thư mục gốc chứa data
train: images/train  # Thư mục chứa ảnh train
val: images/val  # Thư mục chứa ảnh validation

# Định nghĩa các class
names:
  0: ball
""")
        print(f"[INFO] Đã tạo file cấu hình dữ liệu mẫu: {args.data}")
        
    train_yolov8(
        dataset_yaml=args.data,
        model_type=args.model,
        epochs=args.epochs,
        batch_size=args.batch,
        img_size=args.imgsz,
        device=args.device
    )
