"""
Green plant detection using HSV + contour scoring.

Alternative to YOLO for fast, robust weed/plant detection
when lighting conditions are stable.
"""

import cv2
import numpy as np


# HSV ranges for green plants (tunable)
GREEN_LOWER_HSV = np.array([35, 40, 40])      # Lower bound
GREEN_UPPER_HSV = np.array([90, 255, 255])    # Upper bound


def find_green_contours(
    frame,
    hsv_lower=None,
    hsv_upper=None,
    min_area: int = 100,
) -> list:
    """
    Find green contours in frame using HSV thresholding.
    
    Args:
        frame: BGR image from camera
        hsv_lower: HSV lower bound (default GREEN_LOWER_HSV)
        hsv_upper: HSV upper bound (default GREEN_UPPER_HSV)
        min_area: minimum contour area to consider
    
    Returns:
        List of valid contours
    """
    if hsv_lower is None:
        hsv_lower = GREEN_LOWER_HSV
    if hsv_upper is None:
        hsv_upper = GREEN_UPPER_HSV
    
    # Convert BGR to HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Create mask for green
    mask = cv2.inRange(hsv, hsv_lower, hsv_upper)
    
    # Morphology to clean up
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    
    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filter by minimum area
    valid_contours = [c for c in contours if cv2.contourArea(c) >= min_area]
    
    return valid_contours


def score_contour(
    contour,
    frame_width: int,
    frame_height: int,
    use_solidity: bool = True,
) -> float:
    """
    Score a contour based on:
    - Area
    - Center proximity to image center (weighted favor)
    - Solidity (compactness)
    
    Args:
        contour: OpenCV contour
        frame_width: image width
        frame_height: image height
        use_solidity: if True, include solidity in score; else use center weight only
    
    Returns:
        Composite score (higher = better)
    """
    area = cv2.contourArea(contour)
    if area < 1:
        return 0.0
    
    # Get bounding rect to find center
    x, y, w, h = cv2.boundingRect(contour)
    cx = x + w / 2.0
    cy = y + h / 2.0
    
    # Distance from image center
    img_cx = frame_width / 2.0
    img_cy = frame_height / 2.0
    dist = ((cx - img_cx) ** 2 + (cy - img_cy) ** 2) ** 0.5
    
    # Center weight: closer to center = higher weight
    # At image center, weight = 1.0; at distance 200 pixels, weight = 0.5
    # center_weight = 1.0 / (1.0 + dist / 200.0)
    center_penalty = dist * 50.0

    if use_solidity:
        hull = cv2.convexHull(contour)
        hull_area = cv2.contourArea(hull)
        solidity = area / hull_area if hull_area > 0 else 0.0

        score = area * solidity - center_penalty
    else:
        score = area - center_penalty
    
    return score


def find_best_contour(
    contours: list,
    frame,
    use_solidity: bool = True,
) -> tuple | None:
    """
    Find the best (highest scoring) contour.
    
    Args:
        contours: list of contours
        frame: image frame (for dimensions)
        use_solidity: if True, use solidity in scoring
    
    Returns:
        (best_contour, score) or None if no valid contours
    """
    if not contours:
        return None
    
    h, w = frame.shape[:2]
    
    best_score = 0.0
    best_contour = None
    
    for contour in contours:

        area = cv2.contourArea(contour)

        score = score_contour(
            contour,
            w,
            h,
            use_solidity=use_solidity
        )

        print(
            f"[GREEN] area={area:.0f} score={score:.0f}"
        )

        if score > best_score:
            best_score = score
            best_contour = contour
    
    if best_contour is None:
        return None
    
    return best_contour, best_score


def contour_to_detection(contour, class_id: int = 1, confidence: float = 0.95) -> tuple:
    """
    Convert a contour to YOLO-like detection format.
    
    Args:
        contour: OpenCV contour
        class_id: class ID (default 1 for weed)
        confidence: detection confidence score
    
    Returns:
        (class_id, confidence, x1, y1, x2, y2)
    """
    x, y, w, h = cv2.boundingRect(contour)
    x1 = float(x)
    y1 = float(y)
    x2 = float(x + w)
    y2 = float(y + h)
    
    return (class_id, confidence, x1, y1, x2, y2)
