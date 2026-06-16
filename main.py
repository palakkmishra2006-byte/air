import cv2
import mediapipe as mp
import numpy as np
import random

# Initialize MediaPipe Hand Tracking
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.85, min_tracking_confidence=0.8)

# Screen Configurations
width, height = 1280, 720

# UI Design Theme Colors
COLOR_BG_DARK = (34, 30, 28)       # Deep Slate
COLOR_TEXT_MAIN = (245, 242, 240)    # Soft White
COLOR_ACCENT_LINE = (70, 65, 60)     # Divider
COLOR_SLIDER_BG = (50, 45, 42)       # Track BG

# Drawing Colors (BGR format)
colors = [
    (255, 95, 0),    # Electric Cyan
    (90, 220, 90),   # Mint Green
    (80, 80, 255),   # Coral Red
    (0, 210, 255),   # Golden Yellow
    -1               # Prism Dynamic
]
color_names = ["CYAN", "MINT", "CORAL", "GOLD", "PRISM"]
colorIndex = 0

# --- NEW: Adjustable Slider Values ---
brush_size = 15      # Left Slider Control (Range: 5 to 50)
crayon_density = 60  # Right Slider Control (Range: 20 to 100)

# Smoothing Mechanics
xp, yp = 0, 0
smooth_factor = 0.20

# Core App Initialization
cap = cv2.VideoCapture(0)
cap.set(3, width)
cap.set(4, height)
canvas = np.zeros((height, width, 3), dtype=np.uint8)

glitter_hue = 0

def draw_rounded_rect(img, pt1, pt2, color, thickness=-1, radius=12):
    """Draws a smooth rounded rectangle layout element."""
    x1, y1 = pt1
    x2, y2 = pt2
    cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, thickness)
    cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, thickness)
    cv2.circle(img, (x1 + radius, y1 + radius), radius, color, thickness)
    cv2.circle(img, (x2 - radius, y1 + radius), radius, color, thickness)
    cv2.circle(img, (x1 + radius, y2 - radius), radius, color, thickness)
    cv2.circle(img, (x2 - radius, y2 - radius), radius, color, thickness)

def draw_crayon_line(img, x1, y1, x2, y2, color, size, density):
    """Generates a textured wax-crayon sketch effect along a path trajectory."""
    # Interpolate points along the line segment path
    distance = int(np.hypot(x2 - x1, y2 - y1))
    steps = max(distance, 1)
    
    for i in range(steps):
        # Calculate intermediate pixel coordinates
        t = i / steps
        cx = int(x1 + t * (x2 - x1))
        cy = int(y1 + t * (y2 - y1))
        
        # Stamp scatter particles inside the radius area to mimic paper texture grain
        # Density scales the frequency of structural layout gaps
        num_particles = int(size * (density / 100.0) * 1.5)
        for _ in range(num_particles):
            # Normal Gaussian distribution clusters particles naturally near center
            offset_x = int(random.gauss(0, size / 2.5))
            offset_y = int(random.gauss(0, size / 2.5))
            
            # Boundary security check
            rx = cx + offset_x
            ry = cy + offset_y
            if 0 <= rx < width and 0 <= ry < height:
                img[ry, rx] = color

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    # 1. --- RENDER HUD HEADER PANEL ---
    cv2.rectangle(frame, (0, 0), (width, 95), COLOR_BG_DARK, -1)
    cv2.line(frame, (0, 95), (width, 95), COLOR_ACCENT_LINE, 1)
    cv2.putText(frame, "CRAYON STUDIO AI", (30, 42), cv2.FONT_HERSHEY_DUPLEX, 0.6, COLOR_TEXT_MAIN, 1, cv2.LINE_AA)
    cv2.rectangle(frame, (30, 52), (180, 54), (0, 165, 255), -1)

    # CLEAR SCREEN Button
    draw_rounded_rect(frame, (210, 20), (320, 75), (48, 43, 40), -1, radius=10)
    cv2.putText(frame, "CLEAR", (243, 53), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLOR_TEXT_MAIN, 1, cv2.LINE_AA)

    # Color Selectors Render Engine
    for i, col in enumerate(colors):
        x_start = 350 + (i * 165)
        if col == -1:
            for g in range(130):
                hue = int((g / 130) * 180)
                grad_col = cv2.cvtColor(np.uint8([[[hue, 230, 240]]]), cv2.COLOR_HSV2BGR)[0][0]
                cv2.line(frame, (x_start + g, 20), (x_start + g, 75), [int(c) for c in grad_col], 1)
            cv2.rectangle(frame, (x_start, 20), (x_start + 130, 75), COLOR_TEXT_MAIN, 1, cv2.LINE_AA)
            cv2.putText(frame, color_names[i], (x_start + 40, 53), cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLOR_TEXT_MAIN, 1, cv2.LINE_AA)
        else:
            draw_rounded_rect(frame, (x_start, 20), (x_start + 130, 75), col, -1, radius=8)
            text_color = (30, 30, 30) if i == 3 else COLOR_TEXT_MAIN
            cv2.putText(frame, color_names[i], (x_start + 42 if i != 2 else x_start + 38, 53), cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1, cv2.LINE_AA)
        
        if colorIndex == i:
            cv2.rectangle(frame, (x_start + 15, 83), (x_start + 115, 87), (255, 255, 255) if col == -1 else col, -1)

    # 2. --- NEW: RENDER VERTICAL CSS-STYLE SLIDERS ---
    # LEFT SLIDER (Size Control)
    cv2.rectangle(frame, (0, 95), (60, height - 35), COLOR_BG_DARK, -1)
    cv2.line(frame, (60, 95), (60, height - 35), COLOR_ACCENT_LINE, 1)
    draw_rounded_rect(frame, (25, 140), (35, height - 80), COLOR_SLIDER_BG, -1, radius=4)
    # Interactive Handle Mapping for Size
    # Range map brush_size (5-50) to Y pixels (height-80 down to 140)
    size_y = int((height - 80) - ((brush_size - 5) / 45) * (height - 220))
    cv2.circle(frame, (30, size_y), 12, (255, 165, 0), -1, cv2.LINE_AA)
    cv2.putText(frame, "SIZE", (15, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.35, COLOR_TEXT_MAIN, 1, cv2.LINE_AA)
    cv2.putText(frame, str(brush_size), (20, height - 55), cv2.FONT_HERSHEY_SIMPLEX, 0.35, COLOR_TEXT_MAIN, 1, cv2.LINE_AA)

    # RIGHT SLIDER (Density/Texture Control)
    cv2.rectangle(frame, (width - 60, 95), (width, height - 35), COLOR_BG_DARK, -1)
    cv2.line(frame, (width - 60, 95), (width - 60, height - 35), COLOR_ACCENT_LINE, 1)
    draw_rounded_rect(frame, (width - 35, 140), (width - 25, height - 80), COLOR_SLIDER_BG, -1, radius=4)
    # Interactive Handle Mapping for Density
    # Range map crayon_density (20-100) to Y pixels (height-80 down to 140)
    density_y = int((height - 80) - ((crayon_density - 20) / 80) * (height - 220))
    cv2.circle(frame, (width - 30, density_y), 12, (0, 215, 255), -1, cv2.LINE_AA)
    cv2.putText(frame, "GRAIN", (width - 50, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.35, COLOR_TEXT_MAIN, 1, cv2.LINE_AA)
    cv2.putText(frame, f"{crayon_density}%", (width - 50, height - 55), cv2.FONT_HERSHEY_SIMPLEX, 0.35, COLOR_TEXT_MAIN, 1, cv2.LINE_AA)

    # 3. --- MACHINE VISION GESTURE ENGINE ---
    current_gesture = "HOVER"
    
    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            ix = int(hand_landmarks.landmark[8].x * width)
            iy = int(hand_landmarks.landmark[8].y * height)
            mx = int(hand_landmarks.landmark[12].x * width)
            my = int(hand_landmarks.landmark[12].y * height)

            index_up = hand_landmarks.landmark[8].y < hand_landmarks.landmark[6].y
            middle_up = hand_landmarks.landmark[12].y < hand_landmarks.landmark[10].y
            ring_up = hand_landmarks.landmark[16].y < hand_landmarks.landmark[14].y

            # Setup current operating color
            if colorIndex == 4:
                glitter_hue = (glitter_hue + 6) % 180
                current_color = [int(c) for c in cv2.cvtColor(np.uint8([[[glitter_hue, 245, 255]]]), cv2.COLOR_HSV2BGR)[0][0]]
            else:
                current_color = colors[colorIndex]

            # GESTURE: NAVIGATION & SLIDER SELECTION MODE (Two fingers up)
            if index_up and middle_up:
                current_gesture = "MENU NAV"
                xp, yp = 0, 0
                cv2.circle(frame, (ix, iy), 6, (255, 255, 255), -1, cv2.LINE_AA)

                # A. Top Header Interaction Bounding Box
                if iy <= 95:
                    if 210 <= ix <= 320:  
                        canvas = np.zeros((height, width, 3), dtype=np.uint8)
                    else:
                        for i in range(len(colors)):
                            x_start = 350 + (i * 165)
                            if x_start <= ix <= x_start + 130:
                                colorIndex = i
                
                # B. Left Vertical Slider Interaction (Brush Size adjustment)
                elif ix <= 60 and 140 <= iy <= height - 80:
                    # Reverse mathematical map pixel position back to raw size setting value
                    percentage = (height - 80 - iy) / (height - 220)
                    brush_size = int(5 + (percentage * 45))
                    brush_size = max(5, min(50, brush_size)) # Clamp values securely
                
                # C. Right Vertical Slider Interaction (Texture Density adjustment)
                elif ix >= width - 60 and 140 <= iy <= height - 80:
                    percentage = (height - 80 - iy) / (height - 220)
                    crayon_density = int(20 + (percentage * 80))
                    crayon_density = max(20, min(100, crayon_density))

            # GESTURE: CRAYON TEXTURED PAINTING MODE (Only Index finger up)
            elif index_up and not middle_up:
                current_gesture = "PAINT"
                # Safeguard boundaries to prevent accidental painting across header panels or side sliders
                if iy > 105 and 75 <= ix <= width - 75:
                    if xp == 0 and yp == 0:
                        xp, yp = ix, iy

                    curr_x = int(xp + smooth_factor * (ix - xp))
                    curr_y = int(yp + smooth_factor * (iy - yp))

                    if colorIndex == 4: # Rainbow Prism Texturing
                        draw_crayon_line(canvas, xp, yp, curr_x, curr_y, current_color, brush_size, crayon_density)
                        for _ in range(2):
                            rx = curr_x + random.randint(-18, 18)
                            ry = curr_y + random.randint(-18, 18)
                            if 0 <= rx < width and 0 <= ry < height:
                                spark_col = [int(c) for c in cv2.cvtColor(np.uint8([[[random.randint(0, 180), 255, 255]]]), cv2.COLOR_HSV2BGR)[0][0]]
                                canvas[ry, rx] = spark_col
                    else:
                        draw_crayon_line(canvas, xp, yp, curr_x, curr_y, current_color, brush_size, crayon_density)

                    cv2.circle(frame, (curr_x, curr_y), 4, current_color, -1, cv2.LINE_AA)
                    xp, yp = curr_x, curr_y
            
            # GESTURE: SMART ERASER MODE (Fist Made)
            elif not index_up and not middle_up and not ring_up:
                current_gesture = "ERASE"
                xp, yp = 0, 0
                px = int(hand_landmarks.landmark[9].x * width)
                py = int(hand_landmarks.landmark[9].y * height)
                
                cv2.circle(frame, (px, py), 40, (90, 90, 240), 2, cv2.LINE_AA)
                cv2.circle(canvas, (px, py), 40, (0, 0, 0), -1)
            else:
                xp, yp = 0, 0

    # 4. --- RENDER BOTTOM FOOTER STATUS METRICS ---
    cv2.rectangle(frame, (0, height - 35), (width, height), COLOR_BG_DARK, -1)
    cv2.line(frame, (0, height - 35), (width, height - 35), COLOR_ACCENT_LINE, 1)
    status_text = f"MODE: {current_gesture}  |  BRUSH SIZE: {brush_size}px  |  GRAIN DENSITY: {crayon_density}%"
    cv2.putText(frame, status_text, (30, height - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 145), 1, cv2.LINE_AA)

    # 5. --- MASK BLENDING OVERLAY LAYER ---
    imgGray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, imgInv = cv2.threshold(imgGray, 10, 255, cv2.THRESH_BINARY_INV)
    imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
    
    frame = cv2.bitwise_and(frame, imgInv)
    frame = cv2.bitwise_or(frame, canvas)

    cv2.imshow("Crayon Studio Pro AI", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()