import cv2
import face_recognition
import os
import numpy as np

FACES_DIR = "faces"


def capture_face_encoding(emp_name: str, emp_id: str = None):

    os.makedirs(FACES_DIR, exist_ok=True)

    cap = cv2.VideoCapture(0)

    encoding = None
    saved_frame = None

    while True:

        ret, frame = cap.read()

        if not ret:
            continue

        display = frame.copy()
        h, w = display.shape[:2]

        # Guide rectangle
        box_top = h // 4
        box_bottom = 3 * h // 4
        box_left = w // 4
        box_right = 3 * w // 4

        cv2.rectangle(display,
                      (box_left, box_top),
                      (box_right, box_bottom),
                      (0,255,170), 2)

        # Header
        cv2.rectangle(display,(0,0),(w,50),(10,10,30),cv2.FILLED)

        cv2.putText(display,
                    f"REGISTERING: {emp_name.upper()}",
                    (10,32),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0,220,255),
                    2)

        # Resize frame (faster detection)
        small_frame = cv2.resize(frame, (0,0), fx=0.5, fy=0.5)

        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small)
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        # Scale back coordinates
        face_locations = [(top*2, right*2, bottom*2, left*2)
                          for (top,right,bottom,left) in face_locations]

        if len(face_locations) > 0:

            top, right, bottom, left = face_locations[0]

            cv2.rectangle(display,
                          (left, top),
                          (right, bottom),
                          (0,255,150),2)

            cv2.putText(display,
                        "FACE DETECTED",
                        (left, top-10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.75,
                        (0,255,150),
                        2)

            # AUTO CAPTURE
            encoding = face_encodings[0]
            saved_frame = frame.copy()

            cv2.putText(display,
                        "FACE CAPTURED",
                        (10, h-15),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0,255,0),
                        2)

            cv2.imshow("Face Registration", display)
            cv2.waitKey(1000)

            break

        else:

            cv2.putText(display,
                        "Show your face to camera",
                        (10, h-15),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (100,100,255),
                        2)

        cv2.putText(display,
                    "ESC = Cancel",
                    (w-130,h-15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (150,150,150),
                    1)

        cv2.imshow("Face Registration", display)

        if cv2.waitKey(1) & 0xFF == 27:
            encoding = None
            break

    cap.release()
    cv2.destroyAllWindows()

    # Save image
    if encoding is not None and emp_id and saved_frame is not None:

        path = os.path.join(FACES_DIR, f"{emp_id}.jpg")

        cv2.imwrite(path, saved_frame)

        print(f"Face photo saved → {path}")

    return encoding