import cv2
import numpy as np
import time
import os
from green_api_notifier import GreenApiNotifier

def run_opencv_fire_detector():
    """
    OpenCV Real-Time Laptop Camera Fire Detector (Python Core)
    Performs HSV color space thresholding, morphological filtering,
    and contour bounding-box detection on your live webcam.
    Integrates GREEN API WhatsApp alerts with automated cooldown.
    """
    print("=" * 65)
    print("Starting OpenCV Real-Time Fire Detection System on Laptop Camera...")
    print("Press 'q' in the video window to exit.")
    print("=" * 65)

    # Initialize Green API WhatsApp Notifier with 3 target numbers
    id_instance = os.getenv("GREEN_API_ID_INSTANCE", "YOUR_GREEN_API_ID_INSTANCE")
    api_token = os.getenv("GREEN_API_TOKEN_INSTANCE", "YOUR_GREEN_API_TOKEN_INSTANCE")
    recipient_phones = "+91XXXXXXXXXX"


    whatsapp_notifier = GreenApiNotifier(
        id_instance=id_instance,
        api_token_instance=api_token,
        recipient_phones=recipient_phones,
        cooldown_seconds=30
    )

    if whatsapp_notifier.is_configured():
        print(f"[GREEN-API] Configured! WhatsApp alerts will send to {len(whatsapp_notifier.chat_ids)} numbers simultaneously: {whatsapp_notifier.chat_ids}")
    else:

        print("[GREEN-API INFO] Credentials not set. Set GREEN_API_ID_INSTANCE & GREEN_API_TOKEN_INSTANCE to enable live WhatsApp messages.")

    # Initialize Laptop Camera (Device 0)
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("[ERROR] Could not open laptop camera (Device Index 0). Check webcam permissions!")
        return

    # Set camera resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    # Define OpenCV HSV Fire Color Ranges
    # Range 1: Bright Yellow/Orange/Red flames
    lower_fire1 = np.array([0, 80, 180], dtype=np.uint8)
    upper_fire1 = np.array([35, 255, 255], dtype=np.uint8)

    # Range 2: Deep Red flames
    lower_fire2 = np.array([165, 70, 150], dtype=np.uint8)
    upper_fire2 = np.array([180, 255, 255], dtype=np.uint8)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    prev_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[WARNING] Failed to grab frame from laptop camera.")
            break

        # Calculate FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if curr_time > prev_time else 30
        prev_time = curr_time

        # Step 1: Convert BGR -> HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Step 2: Apply OpenCV threshold masks
        mask1 = cv2.inRange(hsv, lower_fire1, upper_fire1)
        mask2 = cv2.inRange(hsv, lower_fire2, upper_fire2)
        mask = cv2.bitwise_or(mask1, mask2)

        # Step 3: Morphological filtering (Blur + Dilate to merge flame particles)
        mask_blurred = cv2.GaussianBlur(mask, (5, 5), 0)
        dilated = cv2.dilate(mask_blurred, kernel, iterations=2)

        # Step 4: Extract Contours
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        fire_detected = False
        contour_count = 0
        max_confidence = 0

        for cnt in contours:
            area = cv2.contourArea(cnt)
            # Minimum fire contour area threshold
            if area > 300:
                fire_detected = True
                contour_count += 1
                x, y, w, h = cv2.boundingRect(cnt)

                # Calculate confidence based on contour area and density
                confidence = min(99, int(70 + (area / 500)))
                if confidence > max_confidence:
                    max_confidence = confidence

                # Draw Bounding Box & Label
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                label = f"FIRE DETECTED {confidence}% [OpenCV]"
                cv2.putText(frame, label, (x, max(20, y - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        # Trigger Green API WhatsApp Fire Alert if fire detected
        if fire_detected and whatsapp_notifier.is_configured():
            whatsapp_notifier.send_fire_alert(
                location="Laptop Camera Feed (Zone A)",
                confidence=max_confidence
            )

        # Status Overlay
        status_text = f"Status: {'CRITICAL - FIRE DETECTED!' if fire_detected else 'NORMAL'}"
        color = (0, 0, 255) if fire_detected else (0, 255, 0)
        cv2.putText(frame, status_text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        cv2.putText(frame, f"FPS: {int(fps)} | Contours: {contour_count}", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        # Show Live Streams
        cv2.imshow("OpenCV Fire Detector - Laptop Camera", frame)
        cv2.imshow("OpenCV Binary Fire Mask", dilated)

        # Break loop on 'q' press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Camera stream closed.")

if __name__ == '__main__':
    run_opencv_fire_detector()

