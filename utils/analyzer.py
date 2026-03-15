import cv2
import numpy as np


def analyze_plate_leftover(image_path):
    img = cv2.imread(image_path)

    if img is None:
        return {
            "success": False,
            "error": "Image could not be read."
        }

    # Resize for stable detection
    img = cv2.resize(img, (800, 800))
    h, w = img.shape[:2]

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (9, 9), 2)

    # Detect circles
    circles = cv2.HoughCircles(
        gray,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=150,
        param1=100,
        param2=35,
        minRadius=140,
        maxRadius=320
    )

    if circles is None:
        return {
            "success": False,
            "error": "No valid plate detected. Please upload a top-view plate image."
        }

    circles = np.round(circles[0, :]).astype("int")

    best_circle = None
    image_center_x = w // 2
    image_center_y = h // 2

    # Best circle choose करो: center ke paas aur bada
    for (x, y, r) in circles:
        center_distance = np.sqrt((x - image_center_x) ** 2 + (y - image_center_y) ** 2)

        if center_distance < 140 and r > 150:
            best_circle = (x, y, r)
            break

    if best_circle is None:
        return {
            "success": False,
            "error": "Plate must be centered and clearly visible."
        }

    x, y, r = best_circle

    # Plate mask
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.circle(mask, (x, y), r, 255, -1)

    plate_area = np.sum(mask == 255)

    if plate_area == 0:
        return {
            "success": False,
            "error": "Plate area could not be calculated."
        }

    # Brightness + texture validation
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    gray_masked = cv2.bitwise_and(gray, gray, mask=mask)
    s_channel = hsv[:, :, 1]
    v_channel = hsv[:, :, 2]

    plate_pixels_gray = gray_masked[mask == 255]
    plate_pixels_s = s_channel[mask == 255]
    plate_pixels_v = v_channel[mask == 255]

    mean_gray = float(np.mean(plate_pixels_gray))
    mean_s = float(np.mean(plate_pixels_s))
    mean_v = float(np.mean(plate_pixels_v))

    # Selfie reject heuristic
    # Plate usually brighter + less textured than selfie
    if mean_gray < 80 or mean_v < 90:
        return {
            "success": False,
            "error": "Image is too dark or not a clear plate image."
        }

    # Plate interior should not be overly saturated everywhere
    if mean_s > 140:
        return {
            "success": False,
            "error": "No valid plate detected. Please upload a clear plate image."
        }

    # Edge density check
    edges = cv2.Canny(gray, 80, 160)
    edges_in_plate = edges[mask == 255]
    edge_ratio = np.sum(edges_in_plate > 0) / len(edges_in_plate)

    # Selfies and busy backgrounds often have high texture/edge density
    if edge_ratio > 0.18:
        return {
            "success": False,
            "error": "Detected object does not look like a food plate."
        }

    # Food detection heuristic
    # Food = more saturated / darker than plain plate
    food_mask = np.zeros((h, w), dtype=np.uint8)

    for i in range(h):
        for j in range(w):
            if mask[i, j] == 255:
                s = hsv[i, j, 1]
                v = hsv[i, j, 2]

                if s > 45 and v < 235:
                    food_mask[i, j] = 255

    # Cleanup
    kernel = np.ones((5, 5), np.uint8)
    food_mask = cv2.morphologyEx(food_mask, cv2.MORPH_OPEN, kernel)
    food_mask = cv2.morphologyEx(food_mask, cv2.MORPH_CLOSE, kernel)

    food_area = np.sum(food_mask == 255)
    leftover_percentage = round((food_area / plate_area) * 100, 2)

    if leftover_percentage > 100:
        leftover_percentage = 100
    if leftover_percentage < 0:
        leftover_percentage = 0

    return {
        "success": True,
        "leftover_percentage": leftover_percentage,
        "plate_area": int(plate_area),
        "food_area": int(food_area)
    }