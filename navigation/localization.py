import cv2


def estimate_position(image_width, bbox):

    x1, y1, x2, y2 = bbox

    center_x = (x1 + x2) // 2

    object_width = x2 - x1

    # -------------------------
    # LEFT / CENTER / RIGHT
    # -------------------------

    if center_x < image_width * 0.35:
        direction = "LEFT"

    elif center_x > image_width * 0.65:
        direction = "RIGHT"

    else:
        direction = "CENTER"

    # -------------------------
    # Distance estimation
    # -------------------------

    if object_width < 80:
        distance = "FAR"

    elif object_width < 180:
        distance = "MEDIUM"

    else:
        distance = "NEAR"

    return direction, distance