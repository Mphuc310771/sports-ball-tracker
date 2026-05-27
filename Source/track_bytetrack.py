import numpy as np
from filterpy.kalman import KalmanFilter
from scipy.optimize import linear_sum_assignment

def box_iou(boxes1, boxes2):
    """
    Tính chỉ số IoU giữa hai danh sách các bounding boxes.
    Args:
        boxes1 (np.ndarray): Shape (N, 4), dạng [x1, y1, x2, y2]
        boxes2 (np.ndarray): Shape (M, 4), dạng [x1, y1, x2, y2]
    Returns:
        iou (np.ndarray): Shape (N, M) chứa giá trị IoU giữa các cặp box
    """
    if boxes1.size == 0 or boxes2.size == 0:
        return np.empty((boxes1.shape[0], boxes2.shape[0]))

    # Tọa độ các vùng giao nhau (intersection)
    lt = np.maximum(boxes1[:, None, :2], boxes2[:, :2])  # [N, M, 2]
    rb = np.minimum(boxes1[:, None, 2:], boxes2[:, 2:])  # [N, M, 2]

    wh = np.clip(rb - lt, a_min=0, a_max=None)  # [N, M, 2]
    area_intersection = wh[:, :, 0] * wh[:, :, 1]  # [N, M]

    # Diện tích của từng box
    area1 = (boxes1[:, 2] - boxes1[:, 0]) * (boxes1[:, 3] - boxes1[:, 1])
    area2 = (boxes2[:, 2] - boxes2[:, 0]) * (boxes2[:, 3] - boxes2[:, 1])

    area_union = area1[:, None] + area2 - area_intersection

    return area_intersection / (area_union + 1e-6)

def iou_distance(atracks, btracks):
    """
    Tính khoảng cách IoU (1 - IoU) giữa các track và detection.
    """
    if len(atracks) == 0 or len(btracks) == 0:
        return np.empty((len(atracks), len(btracks)))
        
    a_boxes = np.array([track.tlbr for track in atracks], dtype=np.float32)
    b_boxes = np.array([track.tlbr for track in btracks], dtype=np.float32)
    
    ious = box_iou(a_boxes, b_boxes)
    cost_matrix = 1.0 - ious
    
    # Thay thế các giá trị NaN/Inf bằng khoảng cách lớn nhất (1.0) để bảo vệ giải thuật Hungarian
    cost_matrix[np.isnan(cost_matrix)] = 1.0
    cost_matrix[np.isinf(cost_matrix)] = 1.0
    
    return cost_matrix

class STrack:
    """
    Lớp biểu diễn một thực thể theo dõi (Single Track) trong ByteTrack.
    """
    _count = 0

    def __init__(self, tlbr, score, class_id):
        # Tọa độ ban đầu [x1, y1, x2, y2]
        self._tlbr = np.asarray(tlbr, dtype=np.float32)
        self.score = score
        self.class_id = class_id
        
        self.track_id = STrack.next_id()
        self.is_activated = False
        self.state = 0  # 0: New, 1: Tracked, 2: Lost, 3: LongLost (Removed)
        
        self.kalman_filter = None
        self.mean = None
        self.covariance = None
        
        self.frame_id = 0
        self.start_frame = 0
        self.tracklet_len = 0
        
        # Lưu lịch sử quỹ đạo của track này: {frame_id: [x1, y1, x2, y2]}
        self.history = {}

    @staticmethod
    def next_id():
        STrack._count += 1
        return STrack._count

    @property
    def tlbr(self):
        """Trả về tọa độ dạng [x1, y1, x2, y2] từ Kalman Filter hoặc bounding box gốc"""
        if self.mean is None:
            return self._tlbr
        ret = self.mean[:4].copy()
        # Chuyển đổi ngược từ [cx, cy, s, r] sang [x1, y1, x2, y2]
        cx, cy, s, r = ret[0], ret[1], ret[2], ret[3]
        
        # Đảm bảo diện tích s và tỷ lệ aspect ratio r luôn dương để tránh lỗi căn bậc hai NaN
        s = max(1e-3, s)
        r = max(1e-3, r)
        
        w = np.sqrt(s * r)
        h = s / (w + 1e-6)
        x1 = cx - w / 2
        y1 = cy - h / 2
        x2 = cx + w / 2
        y2 = cy + h / 2
        return np.array([x1, y1, x2, y2], dtype=np.float32)

    def to_xyah(self):
        """Chuyển đổi [x1, y1, x2, y2] thành [center_x, center_y, area, aspect_ratio]"""
        x1, y1, x2, y2 = self._tlbr
        w = x2 - x1
        h = y2 - y1
        cx = x1 + w / 2.0
        cy = y1 + h / 2.0
        s = w * h
        r = w / (h + 1e-6)
        return np.array([cx, cy, s, r], dtype=np.float32)

    def initiate_kalman(self):
        """Khởi tạo bộ lọc Kalman Filter cho đối tượng bóng"""
        self.kalman_filter = KalmanFilter(dim_x=7, dim_z=4)
        
        # Ma trận chuyển trạng thái F
        self.kalman_filter.F = np.array([
            [1, 0, 0, 0, 1, 0, 0],
            [0, 1, 0, 0, 0, 1, 0],
            [0, 0, 1, 0, 0, 0, 1],
            [0, 0, 0, 1, 0, 0, 0],
            [0, 0, 0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0, 1, 0],
            [0, 0, 0, 0, 0, 0, 1]
        ])
        
        # Ma trận đo lường H
        self.kalman_filter.H = np.array([
            [1, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0, 0],
            [0, 0, 0, 1, 0, 0, 0]
        ])
        
        # Khởi tạo trạng thái ban đầu
        xyah = self.to_xyah()
        self.kalman_filter.x[:4, 0] = xyah
        
        # Thiết lập ma trận hiệp phương sai P, R, Q
        self.kalman_filter.P *= 10.0
        self.kalman_filter.R *= 1.0
        self.kalman_filter.Q *= 0.01

        self.mean = self.kalman_filter.x.reshape(-1)
        self.covariance = self.kalman_filter.P

    def predict(self):
        """Dự đoán vị trí tiếp theo bằng Kalman Filter"""
        # Lưu lại ma trận Q gốc để tránh tích lũy lũy thừa
        q_original = self.kalman_filter.Q.copy()
        if self.state != 1:  # Nếu track bị Lost, tăng nhiễu dự đoán
            self.kalman_filter.Q *= 1.5
        self.kalman_filter.predict()
        # Khôi phục lại ma trận Q gốc
        self.kalman_filter.Q = q_original
        self.mean = self.kalman_filter.x.reshape(-1)
        self.covariance = self.kalman_filter.P

    def update(self, new_track, frame_id):
        """Cập nhật trạng thái Kalman Filter với detection mới"""
        self.frame_id = frame_id
        self.tracklet_len += 1
        
        z = new_track.to_xyah()
        self.kalman_filter.update(z)
        self.mean = self.kalman_filter.x.reshape(-1)
        self.covariance = self.kalman_filter.P
        
        self.score = new_track.score
        self.state = 1  # Đang active (Tracked)
        self.is_activated = True
        
        # Lưu lại vào lịch sử
        self.history[frame_id] = self.tlbr.tolist()

    def mark_lost(self):
        self.state = 2

    def mark_removed(self):
        self.state = 3


class BYTETracker:
    """
    Thuật toán ByteTrack tối ưu cho việc theo dõi bóng di chuyển nhanh và mờ nhòe.
    Tận dụng cả các detection có độ tin cậy thấp.
    """
    def __init__(self, track_thresh=0.45, det_thresh=0.15, match_thresh=0.8, track_buffer=30):
        """
        Args:
            track_thresh (float): Ngưỡng phân chia detection thành high/low confidence.
            det_thresh (float): Ngưỡng tối thiểu để chấp nhận một detection từ SAHI.
            match_thresh (float): Khoảng cách IoU tối đa để ghép cặp (1 - IoU).
            track_buffer (int): Số lượng frame tối đa lưu trữ một track bị lost.
        """
        self.track_thresh = track_thresh
        self.det_thresh = det_thresh
        self.match_thresh = match_thresh
        self.track_buffer = track_buffer
        
        self.tracked_stracks = []  # Các track đang hoạt động (state=1)
        self.lost_stracks = []     # Các track bị mất dấu (state=2)
        self.frame_id = 0

    def update(self, output_results):
        """
        Cập nhật tracker với danh sách detection của frame hiện tại.
        Args:
            output_results (np.ndarray): Mảng detection dạng [x1, y1, x2, y2, confidence, class_id]
        Returns:
            activated_tracks (list): Danh sách các tracks đang hoạt động ở frame hiện tại.
        """
        self.frame_id += 1
        activated_stracks = []
        refind_stracks = []
        lost_stracks = []
        removed_stracks = []

        if len(output_results) > 0:
            # 1. Phân chia detections dựa trên confidence score
            scores = output_results[:, 4]
            bboxes = output_results[:, :4]
            class_ids = output_results[:, 5]

            remain_inds = scores >= self.track_thresh
            inds_low = (scores < self.track_thresh) & (scores >= self.det_thresh)

            # High confidence detections
            dets_high = [STrack(bboxes[i], scores[i], class_ids[i]) for i in np.where(remain_inds)[0]]
            # Low confidence detections (Dùng để bắt bóng bị nhòe - Motion Blur)
            dets_low = [STrack(bboxes[i], scores[i], class_ids[i]) for i in np.where(inds_low)[0]]
        else:
            dets_high = []
            dets_low = []

        # Tạo danh sách các track hiện có để so khớp
        unconfirmed = []
        tracked_stracks = []  # Confirmed tracks
        for track in self.tracked_stracks:
            if not track.is_activated:
                unconfirmed.append(track)
            else:
                tracked_stracks.append(track)

        strack_pool = joint_stracks(tracked_stracks, self.lost_stracks)

        # Dự đoán vị trí mới của các track bằng Kalman Filter
        for track in strack_pool:
            track.predict()

        # --- BƯỚC 1: So khớp Confirmed Tracks với High Confidence Detections ---
        dists = iou_distance(strack_pool, dets_high)
        matches, u_track, u_det = linear_assignment(dists, thresh=self.match_thresh)

        for itracked, idet in matches:
            track = strack_pool[itracked]
            det = dets_high[idet]
            if track.state == 1:
                track.update(det, self.frame_id)
                activated_stracks.append(track)
            else:
                track.update(det, self.frame_id)
                refind_stracks.append(track)

        # --- BƯỚC 2: So khớp các Track chưa được khớp ở bước 1 với Low Confidence Detections ---
        # Chỉ ghép cặp với những track đang active (để tránh nhiễu bắt nhầm track lost từ lâu)
        r_tracked_stracks = [strack_pool[i] for i in u_track if strack_pool[i].state == 1]
        dists = iou_distance(r_tracked_stracks, dets_low)
        matches, u_track_second, u_det_second = linear_assignment(dists, thresh=0.85) # Ngưỡng khớp nới lỏng hơn tí cho bóng nhòe

        for itracked, idet in matches:
            track = r_tracked_stracks[itracked]
            det = dets_low[idet]
            track.update(det, self.frame_id)
            activated_stracks.append(track)

        # Đánh dấu các track vẫn bị mất sau bước 2
        for it in u_track_second:
            track = r_tracked_stracks[it]
            if track.state != 2:
                track.mark_lost()
                lost_stracks.append(track)

        # Các track chưa được khớp từ bước 1 và không nằm trong r_tracked_stracks (ví dụ lost_stracks cũ)
        for it in u_track:
            track = strack_pool[it]
            if track not in r_tracked_stracks:
                if track.state != 2:
                    track.mark_lost()
                    lost_stracks.append(track)

        # --- BƯỚC 3: So khớp Unconfirmed Tracks (Mới tạo ở frame trước) với Dets High ---
        dists = iou_distance(unconfirmed, dets_high)
        matches, u_unconfirmed, u_det_third = linear_assignment(dists, thresh=0.7)
        for itracked, idet in matches:
            unconfirmed[itracked].update(dets_high[idet], self.frame_id)
            activated_stracks.append(unconfirmed[itracked])
        for it in u_unconfirmed:
            track = unconfirmed[it]
            track.mark_removed()
            removed_stracks.append(track)

        # --- BƯỚC 4: Khởi tạo các Track mới từ High Confidence Detections chưa match ---
        for it in u_det:
            det = dets_high[it]
            # Với bóng, ta có thể kích hoạt trực tiếp vì bóng xuất hiện/mất đi liên tục
            new_track = det
            new_track.initiate_kalman()
            new_track.frame_id = self.frame_id
            new_track.start_frame = self.frame_id
            new_track.state = 1
            new_track.is_activated = True
            new_track.history[self.frame_id] = new_track.tlbr.tolist()
            activated_stracks.append(new_track)

        # --- CẬP NHẬT TRẠNG THÁI HỆ THỐNG TRACKS ---
        # Loại bỏ các lost tracks vượt quá thời gian đệm (track_buffer)
        for track in self.lost_stracks:
            if self.frame_id - track.frame_id > self.track_buffer:
                track.mark_removed()
                removed_stracks.append(track)

        # Cập nhật danh sách tracked và lost
        self.tracked_stracks = [t for t in self.tracked_stracks if t.state == 1]
        self.tracked_stracks = joint_stracks(self.tracked_stracks, activated_stracks)
        self.tracked_stracks = joint_stracks(self.tracked_stracks, refind_stracks)
        
        self.lost_stracks = sub_stracks(self.lost_stracks, self.tracked_stracks)
        self.lost_stracks.extend(lost_stracks)
        self.lost_stracks = sub_stracks(self.lost_stracks, removed_stracks)
        
        self.tracked_stracks = [t for t in self.tracked_stracks if t.state == 1]
        self.lost_stracks = [t for t in self.lost_stracks if t.state == 2]

        return self.tracked_stracks


def joint_stracks(tlista, tlistb):
    exists = {}
    res = []
    for t in tlista:
        exists[t.track_id] = True
        res.append(t)
    for t in tlistb:
        if not exists.get(t.track_id, False):
            exists[t.track_id] = True
            res.append(t)
    return res

def sub_stracks(tlista, tlistb):
    stracks = {}
    for t in tlistb:
        stracks[t.track_id] = True
    return [t for t in tlista if not stracks.get(t.track_id, False)]

def linear_assignment(cost_matrix, thresh):
    if cost_matrix.size == 0:
        return np.empty((0, 2), dtype=int), tuple(range(cost_matrix.shape[0])), tuple(range(cost_matrix.shape[1]))
    
    matches = []
    # Giải thuật Hungarian toán tối ưu chi phí phân công
    row_ind, col_ind = linear_sum_assignment(cost_matrix)
    for r, c in zip(row_ind, col_ind):
        if cost_matrix[r, c] <= thresh:
            matches.append((r, c))
            
    unmatched_rows = tuple(set(range(cost_matrix.shape[0])) - set(row_ind))
    unmatched_cols = tuple(set(range(cost_matrix.shape[1])) - set(col_ind))
    
    # Bổ sung các cặp khớp bị loại do vượt ngưỡng vào hàng/cột chưa khớp
    for r, c in zip(row_ind, col_ind):
        if cost_matrix[r, c] > thresh:
            unmatched_rows += (r,)
            unmatched_cols += (c,)
            
    return np.array(matches, dtype=int), unmatched_rows, unmatched_cols


# ==========================================
# MODULE NỘI SUY (INTERPOLATION) & GỘP VẾT CHO TRACKS
# ==========================================
def interpolate_tracks(tracked_results_history, max_gap=15):
    """
    Thực hiện gộp vết bị đứt quãng (ID Switch) và nội suy tuyến tính (Linear Interpolation) 
    cho tọa độ bounding box của quả bóng khi bị mất dấu tạm thời trong thời gian ngắn (<= max_gap).
    
    Args:
        tracked_results_history (dict): Lịch sử vị trí dưới dạng: {track_id: {frame_id: [x1, y1, x2, y2]}}
        max_gap (int): Khoảng cách frame tối đa được phép gộp vết và nội suy.
        
    Returns:
        interpolated_history (dict): Lịch sử vị trí sau khi đã gộp vết và nội suy.
    """
    if not tracked_results_history:
        return {}
        
    # --- BƯỚC 1: Gộp các track ID của quả bóng di chuyển lệch pha (giải quyết ID Switch) ---
    track_infos = []
    for track_id, frames in tracked_results_history.items():
        if not frames:
            continue
        sorted_f = sorted(frames.keys())
        track_infos.append({
            'id': track_id,
            'start': sorted_f[0],
            'end': sorted_f[-1],
            'frames': frames.copy()
        })
    
    # Sắp xếp các track theo frame xuất hiện đầu tiên
    track_infos.sort(key=lambda x: x['start'])
    
    merged_tracks = []
    for info in track_infos:
        matched = False
        # Tìm xem có thể ghép info này vào sau một track đã gộp nào trước đó không
        for m_info in merged_tracks:
            # Nếu track này bắt đầu sau khi track kia kết thúc và khoảng trống giữa chúng <= max_gap
            if info['start'] > m_info['end'] and (info['start'] - m_info['end']) <= max_gap:
                # Kiểm tra khoảng cách không gian giữa điểm cuối của track cũ và điểm đầu của track mới
                last_frame = m_info['end']
                first_frame = info['start']
                box_last = m_info['frames'][last_frame]
                box_first = info['frames'][first_frame]
                
                cx_last = (box_last[0] + box_last[2]) / 2.0
                cy_last = (box_last[1] + box_last[3]) / 2.0
                cx_first = (box_first[0] + box_first[2]) / 2.0
                cy_first = (box_first[1] + box_first[3]) / 2.0
                
                spatial_dist = np.sqrt((cx_last - cx_first)**2 + (cy_last - cy_first)**2)
                
                # Chỉ cho phép gộp nếu khoảng cách di chuyển hợp lý (ví dụ <= 300 pixel)
                if spatial_dist <= 300.0:
                    # Gộp lịch sử frame và cập nhật frame kết thúc
                    m_info['frames'].update(info['frames'])
                    m_info['end'] = info['end']
                    matched = True
                    break
        if not matched:
            merged_tracks.append(info)
            
    # Tạo history mới sau khi gộp vết
    merged_history = {info['id']: info['frames'] for info in merged_tracks}
    
    # --- BƯỚC 2: Thực hiện nội suy tuyến tính trên các track đã gộp ---
    interpolated_history = {}
    
    for track_id, frames in merged_history.items():
        interpolated_history[track_id] = {}
        if len(frames) < 2:
            interpolated_history[track_id] = frames.copy()
            continue
            
        sorted_frames = sorted(frames.keys())
        interpolated_history[track_id][sorted_frames[0]] = frames[sorted_frames[0]]
        
        for i in range(len(sorted_frames) - 1):
            f1 = sorted_frames[i]
            f2 = sorted_frames[i+1]
            box1 = np.array(frames[f1])
            box2 = np.array(frames[f2])
            
            gap = f2 - f1
            interpolated_history[track_id][f1] = box1.tolist()
            interpolated_history[track_id][f2] = box2.tolist()
            
            # Thực hiện nội suy tuyến tính cho các frame bị thiếu ở giữa
            if 1 < gap <= max_gap:
                for f_mid in range(f1 + 1, f2):
                    t = (f_mid - f1) / gap
                    box_mid = (1.0 - t) * box1 + t * box2
                    interpolated_history[track_id][f_mid] = box_mid.tolist()
                    
    return interpolated_history
