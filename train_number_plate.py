from ultralytics import YOLO
import cv2
import easyocr
from datetime import datetime

# Load YOLOv8 number plate detection model
model = YOLO("https://github.com/ultralytics/ultralytics/releases/download/v8.0/yolov8n-plates.pt")

# Initialize EasyOCR reader
reader = easyocr.Reader(['en'])

# Open webcam
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # YOLO detection
    results = model(frame, conf=0.5)  # confidence threshold 50%

    for result in results:
        boxes = result.boxes.xyxy.cpu().numpy()
        for (x1, y1, x2, y2) in boxes:
            x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])
            # Crop plate for OCR
            plate_img = frame[y1:y2, x1:x2]
            # OCR
            text = reader.readtext(plate_img)
            if text:
                plate_number = text[0][1]  # text[0] = (bbox, text, confidence)
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[{timestamp}] Number Plate Detected: {plate_number}")
            
            # Draw rectangle
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
            if text:
                cv2.putText(frame, plate_number, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 2)

    # Show webcam feed
    cv2.imshow("License Plate Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
