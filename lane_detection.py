import cv2
import numpy as np


VIDEO_PATH = "input.mp4"
DEBUG = True  # show intermediate windows

# ROI trapezoid 
ROI = [(0.05, 1.00), (0.42, 0.62), (0.58, 0.62), (0.95, 1.00)]

# White/yellow mask 
WHITE_L_MIN = 165  # lowered for dashed white; 
YELLOW_H_MIN, YELLOW_H_MAX = 15, 40

# Canny
CANNY_LOW, CANNY_HIGH = 50, 150

# Hough 
HOUGH_THRESHOLD = 20
HOUGH_MIN_LINE_LEN = 15
HOUGH_MAX_LINE_GAP = 200


# Segment filtering
MIN_ABS_SLOPE = 0.35

# Drawing range (prevents long lines)
DRAW_Y_TOP_RATIO = 0.68  # draw from 68% down to bottom

# Temporal smoothing
EMA_ALPHA = 0.07  
MAX_MISSING_FRAMES = 160  # keep last line for N frames if missing


#EMA + hold last
class LineTracker:
    def __init__(self, alpha=0.10, max_missing=15):
        self.alpha = alpha
        self.max_missing = max_missing
        self.left = None   # (m,b)
        self.right = None  # (m,b)
        self.miss_left = 0
        self.miss_right = 0

    def _ema(self, old, new):
        if old is None:
            return new
        return (self.alpha * new[0] + (1 - self.alpha) * old[0],
                self.alpha * new[1] + (1 - self.alpha) * old[1])

    def update(self, left_fit, right_fit):
        # left
        if left_fit is not None:
            self.left = self._ema(self.left, left_fit)
            self.miss_left = 0
        else:
            self.miss_left += 1
            if self.miss_left > self.max_missing:
                self.left = None

        # right
        if right_fit is not None:
            self.right = self._ema(self.right, right_fit)
            self.miss_right = 0
        else:
            self.miss_right += 1
            if self.miss_right > self.max_missing:
                self.right = None

        return self.left, self.right


#Color mask + connect dashes
def lane_mask_hls(frame_bgr):
    hls = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HLS)
    H = hls[:, :, 0]
    L = hls[:, :, 1]
    S = hls[:, :, 2]

    # --- WHITE lane (right) ---
    white = cv2.inRange(L, 135, 255) & cv2.inRange(S, 0, 120)


    # --- YELLOW lane (left) ---
    yellow = cv2.inRange(H, 15, 40) & cv2.inRange(S, 80, 255) & cv2.inRange(L, 30, 255)

    mask = cv2.bitwise_or(white, yellow)

    # Connect dashes but keep line 
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 21))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)

    return mask




#Edges inside mask

def edges_in_mask(frame_bgr, mask):
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, CANNY_LOW, CANNY_HIGH)
    edges = cv2.bitwise_and(edges, mask)  
    return edges


#ROI
def apply_roi(binary):
    h, w = binary.shape[:2]
    roi_mask = np.zeros_like(binary)

    poly = np.array([[
        (int(ROI[0][0] * w), int(ROI[0][1] * h)),
        (int(ROI[1][0] * w), int(ROI[1][1] * h)),
        (int(ROI[2][0] * w), int(ROI[2][1] * h)),
        (int(ROI[3][0] * w), int(ROI[3][1] * h)),
    ]], dtype=np.int32)

    cv2.fillPoly(roi_mask, poly, 255)
    out = cv2.bitwise_and(binary, roi_mask)
    return out, roi_mask


#Hough segments
def hough_segments(roi_edges):
    lines = cv2.HoughLinesP(
        roi_edges,
        rho=1,
        theta=np.pi / 180,
        threshold=HOUGH_THRESHOLD,
        minLineLength=HOUGH_MIN_LINE_LEN,
        maxLineGap=HOUGH_MAX_LINE_GAP
    )
    return lines


#Robust fit from segments to 1 left + 1 right
def robust_lane_fit(lines, frame_shape):
    if lines is None:
        return None, None

    h, w = frame_shape[:2]
    mid_x = w / 2

    left_points = []
    right_points = []

    # Collect endpoints
    for seg in lines:
        x1, y1, x2, y2 = seg[0]
        if x2 == x1:
            continue

        slope = (y2 - y1) / (x2 - x1)
        if abs(slope) < MIN_ABS_SLOPE:
            continue

        # classify by slope sign
        intercept = y1 - slope * x1
        x_bottom = (h - intercept) / slope

        if slope < 0 and x_bottom < mid_x:
            left_points.extend([(x1, y1), (x2, y2)])
        elif slope > 0 and x_bottom > mid_x:
            right_points.extend([(x1, y1), (x2, y2)])

    left_fit = fit_line_from_points(left_points) if len(left_points) >= 8 else None
    right_fit = fit_line_from_points(right_points) if len(right_points) >= 8 else None

    return left_fit, right_fit


def fit_line_from_points(points):
    """
    Fit y = m*x + b using least squares, then convert to x = (y-b)/m for drawing.
    We return (m, b). This is stable and doesn't 'wiggle' like quadratic.
    """
    pts = np.array(points, dtype=np.float32)
    xs = pts[:, 0]
    ys = pts[:, 1]

    # Reject extreme outliers 
    x_lo, x_hi = np.percentile(xs, 10), np.percentile(xs, 90)
    keep = (xs >= x_lo) & (xs <= x_hi)
    xs, ys = xs[keep], ys[keep]
    if len(xs) < 6:
        return None

    m, b = np.polyfit(xs, ys, 1)
    if abs(m) < 1e-6:
        return None
    return (float(m), float(b))


# 6) Draw stable lines
def line_to_points(mb, y_top, y_bottom, w, is_left):
    m, b = mb

    # x = (y - b)/m
    x1 = int((y_bottom - b) / m)
    x2 = int((y_top - b) / m)

    if is_left:
        x1 = int(np.clip(x1, 0, w // 2))
        x2 = int(np.clip(x2, 0, w // 2))
    else:
        x1 = int(np.clip(x1, w // 2, w - 1))
        x2 = int(np.clip(x2, w // 2, w - 1))

    return (x1, int(y_bottom)), (x2, int(y_top))


def draw_lanes(frame, left_mb, right_mb):
    h, w = frame.shape[:2]
    y_top = int(h * DRAW_Y_TOP_RATIO)
    y_bottom = h

    overlay = np.zeros_like(frame)

    if left_mb is not None:
        p1, p2 = line_to_points(left_mb, y_top, y_bottom, w, is_left=True)
        cv2.line(overlay, p1, p2, (0, 255, 0), 10)

    if right_mb is not None:
        p1, p2 = line_to_points(right_mb, y_top, y_bottom, w, is_left=False)
        cv2.line(overlay, p1, p2, (0, 255, 0), 10)

    return cv2.addWeighted(frame, 0.8, overlay, 1.0, 0)


def draw_hough_debug(frame, lines):
    dbg = frame.copy()
    if lines is None:
        return dbg
    for seg in lines:
        x1, y1, x2, y2 = seg[0]
        cv2.line(dbg, (x1, y1), (x2, y2), (255, 255, 255), 2)
    return dbg


# MAIN
def main():
    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {VIDEO_PATH}")

    tracker = LineTracker(alpha=EMA_ALPHA, max_missing=MAX_MISSING_FRAMES)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        mask = lane_mask_hls(frame)
        edges = edges_in_mask(frame, mask)
        roi_edges, roi_mask = apply_roi(edges)

        lines = hough_segments(roi_edges)
        left_fit, right_fit = robust_lane_fit(lines, frame.shape)

        # Smooth + hold last good
        left_s, right_s = tracker.update(left_fit, right_fit)

        output = draw_lanes(frame, left_s, right_s)
        cv2.imshow("Lane Detection (Stable - Dashed OK)", output)

        if DEBUG:
            cv2.imshow("Mask (HLS + closing)", mask)
            cv2.imshow("Edges in mask", edges)
            cv2.imshow("ROI edges", roi_edges)
            cv2.imshow("Hough segments", draw_hough_debug(frame, lines))

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
