import cv2
import numpy as np
import easyocr
import time

BLUE = (255, 0, 0)
GREEN = (0, 255, 0)
RED = (0, 0, 255)


# Static IP address assigned in AP Mode
VIDEO = "./Videos/video_test1.mp4"

def getCroppedTag(rect, src):
    center, size, theta = rect
    if(theta<-45):
        theta=theta+90
        size = (size[1],size[0])
    center, size = tuple(map(int, center)), tuple(map(int, size))
    M = cv2.getRotationMatrix2D(center, theta, 1.0)
    dst = cv2.warpAffine(src, M, (src.shape[1],src.shape[0]))
    out = cv2.getRectSubPix(dst, size, center)
    return out

def main():

    reader = easyocr.Reader(["en"], gpu=False, detector=True, recognizer=True)

    print(f"Video from directory: {VIDEO}")
    cap = cv2.VideoCapture(VIDEO)

    if not cap.isOpened():
        print("Error: Could not open video stream.")
        return

    frame_count = 0

    latest_detections = []
    latest_thresh = None
    out = None
    out_digits = None
    rect0 = None
    box0 = None

    fps = cap.get(cv2.CAP_PROP_FPS)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame from ESP32 feed.")
            break

        frame_count += 1

        now = time.time()

        # Process every 10th frame to significantly reduce flicker and lower CPU load
        if frame_count % 10 == 0:
            # Thresholding to find USP Tag
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (7, 7), 0)

            thresh = None

            # Otsu
            _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            thresh = cv2.bitwise_not(thresh)

            latest_thresh = cv2.cvtColor(thresh, cv2.COLOR_GRAY2RGB)

            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            # Find USP Tag
            for cnt in contours:
                rect=cv2.minAreaRect(cnt)
                center, size, theta = rect
                if(theta<-45):
                    size = (size[1],size[0])
                w,h = size
                if(h!=0):
                    ratio = w/h
                box = cv2.boxPoints(rect)
                box = np.int_(box)
                if(cv2.contourArea(cnt)>5000 and cv2.contourArea(cnt)<100000 and ratio>1.8 and ratio<2.6):
                    box0=box
                    rect0=rect

            if rect0 is not None:
                # Crop around USP tag
                out = getCroppedTag(rect0, frame)
                x_start, x_end = np.int_(0.4*out.shape[1]), out.shape[1]
                y_start, y_end = 0, np.int_(0.3*out.shape[0])
                crop = out[y_start:y_end, x_start:x_end]

                # Thresholding to find digits
                gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
                blur = cv2.GaussianBlur(gray, (1, 1), 0)

                # Adaptative thresholding
                thresh = cv2.adaptiveThreshold(blur,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY_INV,11,2)

                latest_thresh = cv2.cvtColor(thresh, cv2.COLOR_GRAY2RGB)

                contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                # Collect all valid digit bounding boxes first
                digit_boxes = []
                for cnt in contours:
                    x, y, w, h = cv2.boundingRect(cnt)
                    area = w * h

                    # Filter by position
                    if(x<0.05*crop.shape[1] or x>0.95*crop.shape[1]):
                        continue
                                
                    # Filter by size
                    if area > 50 and 1 < w < 50 and 1 < h < 50:
                        digit_boxes.append((x, y, w, h))

                        # Sort bounding boxes from Left to Right (x-coordinate) 
                digit_boxes = sorted(digit_boxes, key=lambda b: b[0])

                current_frame_detections = []

                for (x, y, w, h) in digit_boxes:
                    pad = 1
                    y1 = max(0, y - pad)
                    y2 = min(frame.shape[0], y + h + pad)
                    x1 = max(0, x - pad)
                    x2 = min(frame.shape[1], x + w + pad)
                                
                    roi = thresh[y1:y2, x1:x2]
                    try:
                        roi_resized = cv2.resize(roi,None, fx=3,fy=3)
                        #prediction = reader.readtext(roi_resized, allowlist="0123456789")
                        prediction = reader.recognize(roi_resized, allowlist="0123456789")
                        for bbox, text, confidence in prediction:
                            if confidence > 0.95:
                                current_frame_detections.append((x, y, w, h, text, confidence, GREEN))
                            elif confidence > 0.7:
                                current_frame_detections.append((x, y, w, h, text, confidence, RED))
                    except Exception:
                        continue

                latest_detections = current_frame_detections

        if out is not None:
            out_digits = out.copy()
            # Draw boxes consistently every frame using the latest stable detection 
            full_number_string = ""
            for (x, y, w, h, digit, conf, color) in latest_detections:
                cv2.rectangle(out_digits, (x_start+x, y), (x_start+x+w, y+h), color, 1)
                full_number_string += digit

            out_digits = cv2.resize(out_digits, (480,320))

            # If digits are found on screen, print the combined sequence at the top
            if len(full_number_string) > 0:
                if len(full_number_string) == 9:
                    cv2.putText(out_digits, f"Detected Number: {full_number_string}", (5, out_digits.shape[0]-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, BLUE, 1)
                else:
                    cv2.putText(out_digits, f"Tag Not Accepted. Reason: Number Lenght.", (5, out_digits.shape[0]-30),
                                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, RED, 1)
                    cv2.putText(out_digits, f"Detected Number: {full_number_string}", (5, out_digits.shape[0]-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, RED, 1)
                    
            else:
                cv2.putText(out_digits, f"Tag Not Accepted. Reason: No Digits Found.", (5, out_digits.shape[0]-30),
                                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, RED, 1)
                cv2.putText(out_digits, f"Detected Number: None", (5, out_digits.shape[0]-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, RED, 1)

        if(box0 is not None):
            cv2.drawContours(frame, [box0], 0, BLUE, 2)
        cv2.imshow("Multi-Digit ESP32 Recognition", frame)

        if out_digits is not None:
            cv2.imshow("Numbers", out_digits)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        timeDiff = time.time() - now
        if (timeDiff < 1.0/(fps)): time.sleep( 1.0/(fps) - timeDiff )
        
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()