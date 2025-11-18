import cv2
import easyocr
from ultralytics import YOLO
from db import is_red_flagged, log_vehicle
import pygame
import time
import torch

# ---------- INITIAL SETUP ----------
pygame.mixer.init()
ALERT_SOUND = "alert.mp3"

# Load YOLOv8 model in half precision (faster)
device = "cuda" if torch.cuda.is_available() else "cpu"
model = YOLO("yolov8n.pt")
model.to(device)
if device == "cuda":
    model.model.half()  # use FP16 for speed if GPU

# EasyOCR reader
reader = easyocr.Reader(['en'], gpu=torch.cuda.is_available())

# Open webcam
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FPS, 30)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

print("✅ Camera started — press 'q' to quit.")

last_detect_time = 0
DETECTION_INTERVAL = 0.3  # seconds between YOLO runs
FRAME_SKIP = 1             # process every 2nd frame for better speed

frame_count = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame_count += 1

    # Skip frames for speed
    if frame_count % FRAME_SKIP != 0:
        cv2.imshow("Number Plate Detection", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        continue

    # Run YOLO detection only every few ms
    if time.time() - last_detect_time < DETECTION_INTERVAL:
        cv2.imshow("Number Plate Detection", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        continue
    last_detect_time = time.time()

    # ---------- YOLO DETECTION ----------
    results = model(frame, verbose=False)
    if not results:
        continue

    for r in results:
        if r.boxes is None or len(r.boxes) == 0:
            continue

        # Sort detections by confidence (use the best one only)
        detections = sorted(r.boxes.data.cpu().numpy(), key=lambda x: x[4], reverse=True)
        x1, y1, x2, y2, conf, cls = detections[0][:6]
        x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])
        plate_crop = frame[y1:y2, x1:x2]

        # ---------- OCR ----------
        ocr_results = reader.readtext(plate_crop, detail=1)
        if not ocr_results:
            continue

        # Combine multiple lines into one
        detected_lines = [text.strip().upper().replace(" ", "") for (_, text, _) in ocr_results]
        full_plate = "".join(detected_lines)

        if not (8 <= len(full_plate) <= 10):
            continue

        # ---------- DATABASE + ALERT ----------
        status = "redflagged" if is_red_flagged(full_plate) else "normal"
        log_vehicle(full_plate, status)

        color = (0, 0, 255) if status == "redflagged" else (0, 255, 0)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, full_plate, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        if status == "redflagged":
            print(f"🚨 ALERT: Red-flagged vehicle detected → {full_plate}")
            pygame.mixer.music.load(ALERT_SOUND)
            pygame.mixer.music.play()
        else:
            print(f"✅ Normal vehicle logged → {full_plate}")

    cv2.imshow("Number Plate Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ---------- CLEANUP ----------
cap.release()
cv2.destroyAllWindows()
