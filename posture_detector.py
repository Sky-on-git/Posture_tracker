

import math, time, cv2, numpy as np, mediapipe as mp
from mediapipe.framework.formats import landmark_pb2
from mediapipe.python.solutions import drawing_utils, pose
from pose_library import SuryaNamaskarSequence

BaseOptions = mp.tasks.BaseOptions
PoseLandmarker = mp.tasks.vision.PoseLandmarker
PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
PoseLandmarkerResult = mp.tasks.vision.PoseLandmarkerResult
RunningMode = mp.tasks.vision.RunningMode

model_path = r"C:\Users\Admin\Documents\posture detector\pose_landmarker_heavy.task"

def draw_pose(image_rgb, result):
    """Draw pose landmarks on the image"""
    image = np.copy(image_rgb)
    if result.pose_landmarks:
        lm_list = result.pose_landmarks[0]
        proto = landmark_pb2.NormalizedLandmarkList()
        for lm in lm_list:
            proto.landmark.add(x=lm.x, y=lm.y, z=lm.z, visibility=lm.visibility, presence=lm.presence)
        
        drawing_utils.draw_landmarks(
            image, proto, pose.POSE_CONNECTIONS,
            landmark_drawing_spec=drawing_utils.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
            connection_drawing_spec=drawing_utils.DrawingSpec(color=(255, 0, 0), thickness=2),
        )
    return image

def draw_feedback(image_bgr, feedback_lines, extra_text=""):
    """Draw feedback overlay on image"""
    img = image_bgr.copy()
    h, w, _ = img.shape
    overlay = img.copy()
    cv2.rectangle(overlay, (10, 10), (w - 10, 10 + 25 * (len(feedback_lines) + 2)), (0, 0, 0), -1)
    img = cv2.addWeighted(overlay, 0.4, img, 0.6, 0)
    y = 35
    if extra_text:
        cv2.putText(img, extra_text, (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)
        y += 30
    for line in feedback_lines[:5]:
        cv2.putText(img, line, (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)
        y += 25
    return img

options = PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=model_path),
    running_mode=RunningMode.VIDEO,
)

with PoseLandmarker.create_from_options(options) as landmarker:
    cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("ERROR: Cannot open camera.")
        raise SystemExit(1)

    cv2.namedWindow("Surya Namaskar Trainer", cv2.WINDOW_NORMAL)
    sequence = SuryaNamaskarSequence()
    
    # CRITICAL: Initialize timestamp_ms here
    timestamp_ms = 0

    print("Press 's' to start Surya Namaskar sequence (hands-free auto-advance)")
    print("Press 'q' to quit")

    while True:
        ok, frame_bgr = cap.read()
        if not ok:
            time.sleep(0.05)
            continue

        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        
        # CRITICAL: Use and increment timestamp_ms
        result = landmarker.detect_for_video(mp_image, timestamp_ms)
        timestamp_ms += 33  # Increase by ~33ms per frame (30 FPS)

        feedback = []
        extra_text = f"Pose {sequence.current_pose_index + 1}/12: {sequence.get_current_pose_name()}"

        if result.pose_landmarks:
            lm = result.pose_landmarks[0]
            eval_result, should_advance = sequence.evaluate_current_pose(lm)
            
            if eval_result:
                feedback = eval_result["feedback"]
                extra_text += f" | Score: {eval_result['score']:.2f}"
                
                if should_advance:
                    sequence.advance_to_next_pose()

        pose_drawn = draw_pose(frame_rgb, result)
        show_bgr = cv2.cvtColor(pose_drawn, cv2.COLOR_RGB2BGR)
        show_bgr = draw_feedback(show_bgr, feedback, extra_text)
        
        # Rotate 180 degrees
        # show_bgr = cv2.rotate(show_bgr, cv2.ROTATE_180)
        
        cv2.imshow("Surya Namaskar Trainer", show_bgr)
        
        key = cv2.waitKey(30) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("s"):
            sequence.reset_sequence()
            print("\n✓ Starting Surya Namaskar sequence from beginning!")

    cap.release()
    cv2.destroyAllWindows()
