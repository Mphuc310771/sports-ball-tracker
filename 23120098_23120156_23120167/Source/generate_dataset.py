import os
import cv2
import numpy as np
import random

def create_synthetic_dataset(dest_dir, num_train=100, num_val=20, width=640, height=640):
    """
    Tạo dữ liệu ảnh giả lập quả bóng trên nền cỏ xanh kèm nhãn YOLO để chạy train model.
    """
    for split, count in [('train', num_train), ('val', num_val)]:
        img_dir = os.path.join(dest_dir, 'images', split)
        lbl_dir = os.path.join(dest_dir, 'labels', split)
        os.makedirs(img_dir, exist_ok=True)
        os.makedirs(lbl_dir, exist_ok=True)
        
        print(f"[INFO] Đang sinh {count} ảnh cho tập {split}...")
        
        for idx in range(count):
            # 1. Tạo nền cỏ màu xanh ngẫu nhiên
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            g_val = random.randint(120, 160)
            frame[:] = (random.randint(20, 40), g_val, random.randint(20, 40))  # Green background
            
            # Vẽ các đường vạch cỏ màu trắng làm nhiễu nền
            for _ in range(random.randint(2, 5)):
                pt1 = (random.randint(0, width), random.randint(0, height))
                pt2 = (random.randint(0, width), random.randint(0, height))
                cv2.line(frame, pt1, pt2, (255, 255, 255), random.randint(1, 3))
                
            # 2. Vẽ quả bóng ngẫu nhiên
            ball_r = random.randint(8, 16)
            cx = random.randint(ball_r + 50, width - ball_r - 50)
            cy = random.randint(ball_r + 50, height - ball_r - 50)
            
            # Chọn màu bóng ngẫu nhiên: Trắng, Vàng neon, hoặc Cam
            ball_color = random.choice([
                (255, 255, 255),  # Trắng
                (0, 255, 255),    # Vàng
                (0, 165, 255)     # Cam
            ])
            
            cv2.circle(frame, (cx, cy), ball_r, ball_color, -1)
            # Thêm viền đen và vân bóng
            cv2.circle(frame, (cx, cy), ball_r, (0, 0, 0), 1)
            for angle in range(0, 360, 90):
                rad = np.radians(angle)
                ex = int(cx + ball_r * np.cos(rad))
                ey = int(cy + ball_r * np.sin(rad))
                cv2.line(frame, (cx, cy), (ex, ey), (0, 0, 0), 1)
                
            # 3. Lưu ảnh
            img_path = os.path.join(img_dir, f"syn_ball_{idx:04d}.jpg")
            cv2.imwrite(img_path, frame)
            
            # 4. Tạo và lưu nhãn YOLO [class_id, x_center, y_center, width, height]
            x_center = cx / width
            y_center = cy / height
            w_box = (ball_r * 2 + 4) / width
            h_box = (ball_r * 2 + 4) / height
            
            lbl_path = os.path.join(lbl_dir, f"syn_ball_{idx:04d}.txt")
            with open(lbl_path, 'w') as f:
                f.write(f"0 {x_center:.6f} {y_center:.6f} {w_box:.6f} {h_box:.6f}\n")

if __name__ == "__main__":
    dest_path = r"d:\Code\HKII-2026\CV-TH\data"
    create_synthetic_dataset(dest_path)
    print("[SUCCESS] Đã sinh xong tập dữ liệu giả lập tại:", dest_path)
