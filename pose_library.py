# # pose_library.py
# import numpy as np

# # --------- Helpers ---------
# def angle(a, b, c):
#     a = np.array([a.x, a.y])
#     b = np.array([b.x, b.y])
#     c = np.array([c.x, c.y])
#     ba = a - b
#     bc = c - b
#     cos = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
#     return np.degrees(np.arccos(np.clip(cos, -1.0, 1.0)))

# def dist(p1, p2):
#     p1 = np.array([p1.x, p1.y])
#     p2 = np.array([p2.x, p2.y])
#     return np.linalg.norm(p1 - p2)

# # --------- Pushup module ---------
# class PushupChecker:
#     def __init__(self):
#         self.rep_count = 0
#         self.is_down = False

#     def evaluate_static(self, lm):
#         """Just form quality, no counting."""
#         feedback = []
#         score = 1.0

#         # Body line: shoulder-hip-knee
#         body_angle = angle(lm[11], lm[23], lm[25])
#         if abs(180 - body_angle) > 15:
#             feedback.append("Keep body in a straight line (no sagging or pike).")
#             score -= 0.3

#         # Elbow angle: shoulder-elbow-wrist
#         elbow_angle = angle(lm[11], lm[13], lm[15])
#         if elbow_angle < 70:
#             feedback.append("Do not go too deep; protect your shoulders.")
#             score -= 0.2
#         elif elbow_angle > 110 and elbow_angle < 160:
#             feedback.append("Bend elbows more at the bottom (aim near 90°).")
#             score -= 0.2

#         # Hand placement relative to shoulders
#         shoulder_width = dist(lm[11], lm[12])
#         hand_width = dist(lm[15], lm[16])
#         ratio = hand_width / (shoulder_width + 1e-6)
#         if not (0.8 <= ratio <= 1.5):
#             feedback.append("Adjust hand width to about shoulder width.")
#             score -= 0.2

#         # Clamp score
#         score = max(0.0, min(1.0, score))
#         is_correct = score > 0.7
#         if is_correct and not feedback:
#             feedback.append("Pushup form looks good.")

#         return {
#             "score": score,
#             "is_correct": is_correct,
#             "feedback": feedback,
#         }

#     def update_rep(self, lm):
#         """Simple rep counter using shoulder vs wrist height."""
#         left_sh = lm[11].y
#         left_wr = lm[15].y
#         close = abs(left_sh - left_wr) < 0.15  # down

#         if close and not self.is_down:
#             self.is_down = True
#         elif not close and self.is_down:
#             self.is_down = False
#             self.rep_count += 1

#         return self.rep_count, self.is_down

# # --------- Surya Namaskar module (example) ---------
# # In pose_library.py

# class SuryaNamaskarPose:
#     @staticmethod
#     def pranamasana(lm):
#         """
#         Evaluate Pranamasana (Prayer Pose):
#         - Palms must be touching (wrists within 5% distance)
#         - Hands must be at chest center (within 8% horizontal deviation)
#         - Hands must be at chest height (within 10% vertical deviation)
#         """
#         feedback = []
#         score = 1.0
        
#         # Landmark references
#         left_wrist = lm[15]
#         right_wrist = lm[16]
#         left_shoulder = lm[11]
#         right_shoulder = lm[12]
        
#         # 1. Palms touching: wrists must be extremely close
#         wrist_distance = dist(left_wrist, right_wrist)
#         max_allowed_distance = 0.05  # 5% of image width
        
#         if wrist_distance > max_allowed_distance:
#             feedback.append(f"❌ Palms NOT touching! Distance: {wrist_distance:.3f} (max: {max_allowed_distance})")
#             score -= 0.4
        
#         # 2. Hands centered horizontally on chest
#         chest_center_x = (left_shoulder.x + right_shoulder.x) / 2
#         wrist_mid_x = (left_wrist.x + right_wrist.x) / 2
#         horizontal_deviation = abs(wrist_mid_x - chest_center_x)
#         max_horizontal_deviation = 0.08  # 8% of image width
        
#         if horizontal_deviation > max_horizontal_deviation:
#             if wrist_mid_x < chest_center_x:
#                 feedback.append(f"❌ Hands too LEFT! Move to chest center (deviation: {horizontal_deviation:.3f})")
#             else:
#                 feedback.append(f"❌ Hands too RIGHT! Move to chest center (deviation: {horizontal_deviation:.3f})")
#             score -= 0.3
        
#         # 3. Hands at chest height (not too high/low)
#         chest_height_y = (left_shoulder.y + right_shoulder.y) / 2 + 0.05  # slight offset below shoulders
#         wrist_mid_y = (left_wrist.y + right_wrist.y) / 2
#         vertical_deviation = abs(wrist_mid_y - chest_height_y)
#         max_vertical_deviation = 0.1  # 10% of image height
        
#         if vertical_deviation > max_vertical_deviation:
#             if wrist_mid_y < chest_height_y:
#                 feedback.append("❌ Hands too HIGH! Lower to chest level")
#             else:
#                 feedback.append("❌ Hands too LOW! Raise to chest level")
#             score -= 0.3
        
#         # 4. Shoulders level (posture check)
#         shoulder_level_diff = abs(left_shoulder.y - right_shoulder.y)
#         if shoulder_level_diff > 0.05:
#             feedback.append("⚠️ Shoulders not level! Stand straight")
#             score -= 0.1
        
#         # Final verdict
#         score = max(0.0, min(1.0, score))
#         is_correct = score > 0.7  # Strict threshold
        
#         if is_correct:
#             feedback = ["✓ PERFECT Pranamasana! Palms together at chest center"]
        
#         return {
#             "score": score,
#             "is_correct": is_correct,
#             "feedback": feedback,
#             "metrics": {
#                 "wrist_distance": wrist_distance,
#                 "horizontal_deviation": horizontal_deviation,
#                 "vertical_deviation": vertical_deviation
#             }
#         }

# # --------- Example registry for multiple poses ---------
# POSE_REGISTRY = {
#     "pushup": PushupChecker,
#     "surya_pranamasana": SuryaNamaskarPose,  # static methods
#     # later: "surya_hastauttanasana": ..., "pullup": ..., etc.
# }


# ----------------------------------------------------------------

# # pose_library.py
# import numpy as np

# # --------- Helpers ---------
# def angle(a, b, c):
#     a = np.array([a.x, a.y])
#     b = np.array([b.x, b.y])
#     c = np.array([c.x, c.y])
#     ba = a - b
#     bc = c - b
#     cos = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
#     return np.degrees(np.arccos(np.clip(cos, -1.0, 1.0)))

# def dist(p1, p2):
#     p1 = np.array([p1.x, p1.y])
#     p2 = np.array([p2.x, p2.y])
#     return np.linalg.norm(p1 - p2)


# #  --------- Pushup module ---------
# class PushupChecker:
#     def __init__(self):
#         self.rep_count = 0
#         self.is_down = False

#     def evaluate_static(self, lm):
#         """Just form quality, no counting."""
#         feedback = []
#         score = 1.0

#         # Body line: shoulder-hip-knee
#         body_angle = angle(lm[11], lm[23], lm[25])
#         if abs(180 - body_angle) > 15:
#             feedback.append("Keep body in a straight line (no sagging or pike).")
#             score -= 0.3

#         # Elbow angle: shoulder-elbow-wrist
#         elbow_angle = angle(lm[11], lm[13], lm[15])
#         if elbow_angle < 70:
#             feedback.append("Do not go too deep; protect your shoulders.")
#             score -= 0.2
#         elif elbow_angle > 110 and elbow_angle < 160:
#             feedback.append("Bend elbows more at the bottom (aim near 90°).")
#             score -= 0.2

#         # Hand placement relative to shoulders
#         shoulder_width = dist(lm[11], lm[12])
#         hand_width = dist(lm[15], lm[16])
#         ratio = hand_width / (shoulder_width + 1e-6)
#         if not (0.8 <= ratio <= 1.5):
#             feedback.append("Adjust hand width to about shoulder width.")
#             score -= 0.2

#         # Clamp score
#         score = max(0.0, min(1.0, score))
#         is_correct = score > 0.7
#         if is_correct and not feedback:
#             feedback.append("Pushup form looks good.")

#         return {
#             "score": score,
#             "is_correct": is_correct,
#             "feedback": feedback,
#         }

#     def update_rep(self, lm):
#         """Simple rep counter using shoulder vs wrist height."""
#         left_sh = lm[11].y
#         left_wr = lm[15].y
#         close = abs(left_sh - left_wr) < 0.15  # down

#         if close and not self.is_down:
#             self.is_down = True
#         elif not close and self.is_down:
#             self.is_down = False
#             self.rep_count += 1

#         return self.rep_count, self.is_down


# # --------- Surya Namaskar Sequence Manager ---------
# class SuryaNamaskarSequence:
#     """
#     Manages the 12-pose sequence of Surya Namaskar.
#     Auto-advances to next pose when current pose is correct.
#     """
    
#     POSE_NAMES = [
#         "Pranamasana (Prayer)",      # 0
#         "Hastauttanasana (Raised Arms)",  # 1
#         "Hasta Padasana (Forward Bend)",  # 2
#         "Ashwa Sanchalanasana (Lunge)",   # 3
#         "Dandasana (Plank)",              # 4
#         "Ashtanga Namaskara (8-Point)",   # 5
#         "Bhujangasana (Cobra)",           # 6
#         "Adho Mukha Svanasana (Down Dog)",# 7
#         "Ashwa Sanchalanasana (Lunge)",   # 8
#         "Hasta Padasana (Forward Bend)",  # 9
#         "Hastauttanasana (Raised Arms)",  # 10
#         "Pranamasana (Prayer)"           # 11
#     ]
    
#     def __init__(self):
#         self.current_pose_index = 0
#         self.hold_timer = 0  # Frames held in correct pose
#         self.required_hold_frames = 45  # ~1.5 seconds at 30fps
        
#     def get_current_pose_name(self):
#         return self.POSE_NAMES[self.current_pose_index]
    
#     def evaluate_current_pose(self, landmarks):
#         """Evaluate current pose and return result + whether to advance"""
#         pose_name = self.get_current_pose_name()
#         result = None
        
#         if "Pranamasana" in pose_name:
#             result = SuryaNamaskarPose.pranamasana(landmarks)
#         elif "Hastauttanasana" in pose_name:
#             result = SuryaNamaskarPose.hastauttanasana(landmarks)
#         # Add other poses here as you implement them
        
#         # Auto-advance logic
#         should_advance = False
#         if result and result["is_correct"]:
#             self.hold_timer += 1
#             if self.hold_timer >= self.required_hold_frames:
#                 should_advance = True
#                 self.hold_timer = 0
#         else:
#             self.hold_timer = 0
            
#         return result, should_advance
    
#     def advance_to_next_pose(self):
#         """Move to next pose in sequence (wraps around)"""
#         self.current_pose_index = (self.current_pose_index + 1) % len(self.POSE_NAMES)
#         print(f"\n✓ ADVANCED TO: {self.get_current_pose_name()}")
        
#     def reset_sequence(self):
#         """Start over from the first pose"""
#         self.current_pose_index = 0
#         self.hold_timer = 0

# # --------- Pranamasana (strict version) ---------
# class SuryaNamaskarPose:
#     @staticmethod
#     def pranamasana(lm):
#         """Strict Pranamasana checker - must be perfect to advance"""
#         feedback = []
#         score = 1.0
        
#         left_wrist = lm[15]
#         right_wrist = lm[16]
#         left_shoulder = lm[11]
#         right_shoulder = lm[12]
        
#         # 1. Palms touching (strict 4% tolerance)
#         wrist_distance = dist(left_wrist, right_wrist)
#         if wrist_distance > 0.04:
#             feedback.append(f"❌ Palms NOT touching! Distance: {wrist_distance:.3f}")
#             score -= 0.5
        
#         # 2. Hands centered on chest (strict 6% tolerance)
#         chest_center_x = (left_shoulder.x + right_shoulder.x) / 2
#         wrist_mid_x = (left_wrist.x + right_wrist.x) / 2
#         horizontal_deviation = abs(wrist_mid_x - chest_center_x)
#         if horizontal_deviation > 0.06:
#             feedback.append(f"❌ NOT centered! Deviation: {horizontal_deviation:.3f}")
#             score -= 0.3
        
#         # 3. Hands at chest height (strict 8% tolerance)
#         chest_height_y = (left_shoulder.y + right_shoulder.y) / 2 + 0.05
#         wrist_mid_y = (left_wrist.y + right_wrist.y) / 2
#         vertical_deviation = abs(wrist_mid_y - chest_height_y)
#         if vertical_deviation > 0.08:
#             feedback.append(f"❌ NOT at chest height! Deviation: {vertical_deviation:.3f}")
#             score -= 0.2
        
#         score = max(0.0, min(1.0, score))
#         is_correct = score > 0.85  # Very strict threshold
        
#         if is_correct:
#             feedback = ["✓ PERFECT! Hold for 1.5 seconds to advance..."]
        
#         return {
#             "score": score,
#             "is_correct": is_correct,
#             "feedback": feedback
#         }
    
#     @staticmethod
#     def hastauttanasana(lm):
#         """
#         Hastauttanasana (Raised Arms Pose):
#         - Arms straight overhead (elbow angle > 160°)
#         - Palms together or parallel (distance < 0.1)
#         - Spine stretched (angle between hip-shoulder-wrist > 160°)
#         """
#         feedback = []
#         score = 1.0
        
#         # Landmarks
#         left_wrist = lm[15]
#         right_wrist = lm[16]
#         left_shoulder = lm[11]
#         right_shoulder = lm[12]
#         left_elbow = lm[13]
#         right_elbow = lm[14]
#         left_hip = lm[23]
#         right_hip = lm[24]
        
#         # 1. Arms straight overhead (elbow angle check)
#         left_elbow_angle = angle(left_shoulder, left_elbow, left_wrist)
#         right_elbow_angle = angle(right_shoulder, right_elbow, right_wrist)
        
#         if left_elbow_angle < 160 or right_elbow_angle < 160:
#             feedback.append(f"❌ Arms NOT straight! Elbow angles: L={left_elbow_angle:.1f}°, R={right_elbow_angle:.1f}° (need >160°)")
#             score -= 0.3
        
#         # 2. Palms together or parallel (distance < 0.1)
#         wrist_distance = dist(left_wrist, right_wrist)
#         if wrist_distance > 0.1:
#             feedback.append(f"❌ Palms too far apart! Distance: {wrist_distance:.3f}")
#             score -= 0.2
        
#         # 3. Spine stretched (angle hip-shoulder-wrist > 160°)
#         # Use left side: hip -> shoulder -> wrist
#         spine_angle = angle(left_hip, left_shoulder, left_wrist)
#         if spine_angle < 160:
#             feedback.append(f"❌ Spine NOT stretched! Angle: {spine_angle:.1f}° (need >160°)")
#             score -= 0.3
        
#         # 4. Hands above head (wrists higher than shoulders)
#         avg_wrist_y = (left_wrist.y + right_wrist.y) / 2
#         avg_shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
        
#         if avg_wrist_y >= avg_shoulder_y:
#             feedback.append("❌ Arms NOT raised overhead!")
#             score -= 0.2
        
#         score = max(0.0, min(1.0, score))
#         is_correct = score > 0.75  # Slightly relaxed for dynamic pose
        
#         if is_correct:
#             feedback = ["✓ PERFECT! Hold the stretch for 1.5 seconds..."]
        
#         return {
#             "score": score,
#             "is_correct": is_correct,
#             "feedback": feedback,
#             "metrics": {
#                 "left_elbow_angle": left_elbow_angle,
#                 "right_elbow_angle": right_elbow_angle,
#                 "wrist_distance": wrist_distance,
#                 "spine_angle": spine_angle
#             }
#         }









# # pose_library.py
# import numpy as np

# # --------- Helpers ---------
# def angle(a, b, c):
#     a = np.array([a.x, a.y])
#     b = np.array([b.x, b.y])
#     c = np.array([c.x, c.y])
#     ba = a - b
#     bc = c - b
#     cos = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
#     return np.degrees(np.arccos(np.clip(cos, -1.0, 1.0)))

# def dist(p1, p2):
#     p1 = np.array([p1.x, p1.y])
#     p2 = np.array([p2.x, p2.y])
#     return np.linalg.norm(p1 - p2)

# #  --------- Pushup module ---------
# class PushupChecker:
#     def __init__(self):
#         self.rep_count = 0
#         self.is_down = False

#     def evaluate_static(self, lm):
#         """Just form quality, no counting."""
#         feedback = []
#         score = 1.0

#         # Body line: shoulder-hip-knee
#         body_angle = angle(lm[11], lm[23], lm[25])
#         if abs(180 - body_angle) > 15:
#             feedback.append("Keep body in a straight line (no sagging or pike).")
#             score -= 0.3

#         # Elbow angle: shoulder-elbow-wrist
#         elbow_angle = angle(lm[11], lm[13], lm[15])
#         if elbow_angle < 70:
#             feedback.append("Do not go too deep; protect your shoulders.")
#             score -= 0.2
#         elif elbow_angle > 110 and elbow_angle < 160:
#             feedback.append("Bend elbows more at the bottom (aim near 90°).")
#             score -= 0.2

#         # Hand placement relative to shoulders
#         shoulder_width = dist(lm[11], lm[12])
#         hand_width = dist(lm[15], lm[16])
#         ratio = hand_width / (shoulder_width + 1e-6)
#         if not (0.8 <= ratio <= 1.5):
#             feedback.append("Adjust hand width to about shoulder width.")
#             score -= 0.2

#         # Clamp score
#         score = max(0.0, min(1.0, score))
#         is_correct = score > 0.7
#         if is_correct and not feedback:
#             feedback.append("Pushup form looks good.")

#         return {
#             "score": score,
#             "is_correct": is_correct,
#             "feedback": feedback,
#         }

#     def update_rep(self, lm):
#         """Simple rep counter using shoulder vs wrist height."""
#         left_sh = lm[11].y
#         left_wr = lm[15].y
#         close = abs(left_sh - left_wr) < 0.15  # down

#         if close and not self.is_down:
#             self.is_down = True
#         elif not close and self.is_down:
#             self.is_down = False
#             self.rep_count += 1

#         return self.rep_count, self.is_down

# # --------- Surya Namaskar Sequence Manager ---------
# class SuryaNamaskarSequence:
#     """
#     Manages the 12-pose sequence with automatic progression.
#     Tracks per-pose state (e.g., max bend angle for flexible poses).
#     """
    
#     POSE_NAMES = [
#         "Pranamasana (Prayer)",           # 0
#         "Hastauttanasana (Raised Arms)",  # 1
#         "Padahastasana (Hand to Foot)",   # 2
#         "Ashwa Sanchalanasana (Lunge)",   # 3
#         "Dandasana (Plank)",              # 4
#         "Ashtanga Namaskara (8-Point)",   # 5
#         "Bhujangasana (Cobra)",           # 6
#         "Adho Mukha Svanasana (Down Dog)",# 7
#         "Ashwa Sanchalanasana (Lunge)",   # 8
#         "Padahastasana (Hand to Foot)",   # 9
#         "Hastauttanasana (Raised Arms)",  # 10
#         "Pranamasana (Prayer)"            # 11
#     ]
    
#     def __init__(self):
#         self.current_pose_index = 0
#         self.hold_timer = 0
#         self.required_hold_frames = 45  # ~1.5 seconds
#         self.pose_state = {}  # Store pose-specific data
        
#     def get_current_pose_name(self):
#         return self.POSE_NAMES[self.current_pose_index]
    
#     def evaluate_current_pose(self, landmarks):
#         """Evaluate current pose and return result + whether to advance"""
#         pose_name = self.get_current_pose_name()
#         result = None
        
#         # Initialize pose state if needed
#         if self.current_pose_index not in self.pose_state:
#             self.pose_state[self.current_pose_index] = {}
        
#         if "Pranamasana" in pose_name:
#             result = SuryaNamaskarPose.pranamasana(landmarks)
#         elif "Hastauttanasana" in pose_name:
#             result = SuryaNamaskarPose.hastauttanasana(landmarks)
#         elif "Padahastasana" in pose_name:
#             result = SuryaNamaskarPose.padahastasana(landmarks, self.pose_state[self.current_pose_index])
        
#         # Auto-advance logic
#         should_advance = False
#         if result and result["is_correct"]:
#             self.hold_timer += 1
#             if self.hold_timer >= self.required_hold_frames:
#                 should_advance = True
#                 self.hold_timer = 0
#                 self.pose_state[self.current_pose_index] = {}  # Reset pose state
#         else:
#             self.hold_timer = 0
            
#         return result, should_advance
    
#     def advance_to_next_pose(self):
#         """Move to next pose in sequence (wraps around)"""
#         self.current_pose_index = (self.current_pose_index + 1) % len(self.POSE_NAMES)
#         print(f"\n✓ ADVANCED TO: {self.get_current_pose_name()}")
        
#     def reset_sequence(self):
#         """Start over from the first pose"""
#         self.current_pose_index = 0
#         self.hold_timer = 0
#         self.pose_state = {}
#         print("\n✓ Sequence restarted from Pranamasana!")

# # --------- Pose Checkers ---------
# class SuryaNamaskarPose:
#     @staticmethod
#     def pranamasana(lm):
#         """Strict Pranamasana checker"""
#         feedback = []
#         score = 1.0
        
#         left_wrist = lm[15]
#         right_wrist = lm[16]
#         left_shoulder = lm[11]
#         right_shoulder = lm[12]
        
#         # 1. Palms touching (4% tolerance)
#         wrist_distance = dist(left_wrist, right_wrist)
#         if wrist_distance > 0.04:
#             feedback.append(f"❌ Palms NOT touching! Distance: {wrist_distance:.3f}")
#             score -= 0.5
        
#         # 2. Hands centered (6% tolerance)
#         chest_center_x = (left_shoulder.x + right_shoulder.x) / 2
#         wrist_mid_x = (left_wrist.x + right_wrist.x) / 2
#         horizontal_deviation = abs(wrist_mid_x - chest_center_x)
#         if horizontal_deviation > 0.06:
#             feedback.append(f"❌ NOT centered! Deviation: {horizontal_deviation:.3f}")
#             score -= 0.3
        
#         # 3. Chest height (8% tolerance)
#         chest_height_y = (left_shoulder.y + right_shoulder.y) / 2 + 0.05
#         wrist_mid_y = (left_wrist.y + right_wrist.y) / 2
#         vertical_deviation = abs(wrist_mid_y - chest_height_y)
#         if vertical_deviation > 0.08:
#             feedback.append(f"❌ Wrong height! Deviation: {vertical_deviation:.3f}")
#             score -= 0.2
        
#         score = max(0.0, min(1.0, score))
#         is_correct = score > 0.85
        
#         if is_correct:
#             feedback = ["✓ PERFECT! Hold for 1.5 seconds..."]
        
#         return {"score": score, "is_correct": is_correct, "feedback": feedback}
    
#     @staticmethod
#     def hastauttanasana(lm):
#         """Hastauttanasana (Raised Arms Pose)"""
#         feedback = []
#         score = 1.0
        
#         left_wrist = lm[15]
#         right_wrist = lm[16]
#         left_shoulder = lm[11]
#         right_shoulder = lm[12]
#         left_elbow = lm[13]
#         right_elbow = lm[14]
#         left_hip = lm[23]
        
#         # 1. Arms straight (elbow angle > 160°)
#         left_elbow_angle = angle(left_shoulder, left_elbow, left_wrist)
#         right_elbow_angle = angle(right_shoulder, right_elbow, right_wrist)
#         if left_elbow_angle < 160 or right_elbow_angle < 160:
#             feedback.append(f"❌ Arms NOT straight! L={left_elbow_angle:.1f}°, R={right_elbow_angle:.1f}°")
#             score -= 0.3
        
#         # 2. Palms together/parallel (< 0.1 distance)
#         wrist_distance = dist(left_wrist, right_wrist)
#         if wrist_distance > 0.1:
#             feedback.append(f"❌ Palms too far! Distance: {wrist_distance:.3f}")
#             score -= 0.2
        
#         # 3. Spine stretched (hip-shoulder-wrist angle > 160°)
#         spine_angle = angle(left_hip, left_shoulder, left_wrist)
#         if spine_angle < 160:
#             feedback.append(f"❌ Spine NOT stretched! Angle: {spine_angle:.1f}°")
#             score -= 0.3
        
#         # 4. Arms overhead (wrists higher than shoulders)
#         avg_wrist_y = (left_wrist.y + right_wrist.y) / 2
#         avg_shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
#         if avg_wrist_y >= avg_shoulder_y:
#             feedback.append("❌ Arms NOT overhead!")
#             score -= 0.2
        
#         score = max(0.0, min(1.0, score))
#         is_correct = score > 0.75
        
#         if is_correct:
#             feedback = ["✓ PERFECT! Hold the stretch..."]
        
#         return {"score": score, "is_correct": is_correct, "feedback": feedback}
    
#     @staticmethod
#     def padahastasana(lm, pose_state):
#         """
#         Padahastasana (Hand to Foot Pose):
#         - Measures forward bend angle
#         - Tracks maximum bend achieved
#         - Approves when person reaches their flexibility limit
#         """
#         feedback = []
#         score = 1.0
        
#         left_wrist = lm[15]
#         right_wrist = lm[16]
#         left_ankle = lm[27]
#         right_ankle = lm[28]
#         left_hip = lm[23]
#         right_hip = lm[24]
#         left_knee = lm[25]
#         right_knee = lm[26]
#         left_shoulder = lm[11]
        
#         # 1. Knees straight (critical for hamstring stretch)
#         left_knee_angle = angle(left_hip, left_knee, left_ankle)
#         right_knee_angle = angle(right_hip, right_knee, right_ankle)
#         if left_knee_angle < 170 or right_knee_angle < 170:
#             feedback.append(f"❌ Knees NOT straight! L={left_knee_angle:.1f}°, R={right_knee_angle:.1f}°")
#             score -= 0.4
        
#         # 2. Forward bend angle (hip-shoulder-wrist)
#         bend_angle = angle(left_hip, left_shoulder, left_wrist)
        
#         # Track maximum bend angle in pose_state
#         if "max_bend_angle" not in pose_state:
#             pose_state["max_bend_angle"] = bend_angle
#             pose_state["stable_frames"] = 0
#         else:
#             # Check if bend angle is improving (decreasing)
#             if bend_angle < pose_state["max_bend_angle"] - 2:
#                 pose_state["max_bend_angle"] = bend_angle
#                 pose_state["stable_frames"] = 0  # Reset on improvement
#             else:
#                 pose_state["stable_frames"] += 1
        
#         # 3. Hand-foot distance (flexibility measure)
#         left_hand_foot_dist = dist(left_wrist, left_ankle)
#         right_hand_foot_dist = dist(right_wrist, right_ankle)
#         avg_distance = (left_hand_foot_dist + right_hand_foot_dist) / 2
        
#         # Acceptable if hands are within 0.3 of feet (or at max flexibility)
#         if avg_distance > 0.3 and pose_state["stable_frames"] < 30:
#             feedback.append(f"❌ Reach further! Hand-foot distance: {avg_distance:.3f}")
#             score -= 0.2
        
#         # 4. Has reached maximum bend (no improvement for 30 frames)
#         if pose_state["stable_frames"] >= 30:
#             feedback.append(f"✓ Reached your max bend! Angle: {pose_state['max_bend_angle']:.1f}°")
#             # Boost score since they can't go further
#             score = min(1.0, score + 0.2)
#         else:
#             feedback.append(f"↘ Keep bending deeper... Current: {bend_angle:.1f}°")
        
#         # 5. Spine not rounded (shoulder-hip-ankle angle should be < 90°)
#         back_angle = angle(left_shoulder, left_hip, left_ankle)
#         if back_angle > 100:
#             feedback.append("❌ Round your back! Keep spine straight")
#             score -= 0.2
        
#         score = max(0.0, min(1.0, score))
#         is_correct = score > 0.70  # Allow lower score if at max flexibility
        
#         return {"score": score, "is_correct": is_correct, "feedback": feedback}

# --------- Additional pose placeholders (add implementations here) ---------
# class PullupChecker:
#     @staticmethod
#     def evaluate(lm):
#         # Implement pullup logic
#         pass




# pose_library.py
import numpy as np

# --------- Helpers ---------
def angle(a, b, c):
    """Calculate angle between three points (a->b->c)"""
    a = np.array([a.x, a.y])
    b = np.array([b.x, b.y])
    c = np.array([c.x, c.y])
    ba = a - b
    bc = c - b
    cos = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    return np.degrees(np.arccos(np.clip(cos, -1.0, 1.0)))

def dist(p1, p2):
    """Calculate distance between two points"""
    p1 = np.array([p1.x, p1.y])
    p2 = np.array([p2.x, p2.y])
    return np.linalg.norm(p1 - p2)

# --------- Surya Namaskar Sequence Manager ---------
class SuryaNamaskarSequence:
    """
    Manages the 12-pose sequence with automatic progression.
    Tracks pose-specific state (e.g., max bend for Padahastasana).
    """
    
    POSE_NAMES = [
        "Pranamasana (Prayer)",             # 0
        "Hastauttanasana (Raised Arms)",    # 1
        "Padahastasana (Hand to Foot)",     # 2
        "Ashwa Sanchalanasana (Lunge - Left)",   # 3: LEFT leg forward
        "Parvatasana (Mountain/Down Dog)",  # 4
        "Ashtanga Namaskara (8-Point)",     # 5
        "Bhujangasana (Cobra)",             # 6
        "Parvatasana (Mountain/Down Dog)",  # 7
        "Ashwa Sanchalanasana (Lunge - Right)",  # 8: RIGHT leg forward
        "Padahastasana (Hand to Foot)",     # 9
        "Hastauttanasana (Raised Arms)",    # 10
        "Pranamasana (Prayer)"              # 11
    ]
    
    def __init__(self):
        self.current_pose_index = 0
        self.hold_timer = 0
        self.required_hold_frames = 45  # ~1.5 seconds at ~30 fps
        self.pose_state = {}  # Store pose-specific data (e.g., max bend)
        
    def get_current_pose_name(self):
        return self.POSE_NAMES[self.current_pose_index]
    
    def evaluate_current_pose(self, landmarks):
        """Evaluate current pose and return result + whether to advance."""
        pose_name = self.get_current_pose_name()
        result = None
        
        # Initialize pose state if needed
        if self.current_pose_index not in self.pose_state:
            self.pose_state[self.current_pose_index] = {}
        
        if "Pranamasana" in pose_name:
            result = SuryaNamaskarPose.pranamasana(landmarks)
        
        elif "Hastauttanasana" in pose_name:
            result = SuryaNamaskarPose.hastauttanasana(landmarks)
        
        elif "Padahastasana" in pose_name:
            # Pass per-pose state to allow “max bend” logic
            result = SuryaNamaskarPose.padahastasana(
                landmarks, self.pose_state[self.current_pose_index]
            )
        
        elif "Ashwa Sanchalanasana" in pose_name:
            # Step 4: left leg forward   (index 3)
            # Step 9: right leg forward  (index 8)
            expected_front_leg = None
            if self.current_pose_index == 3:
                expected_front_leg = "left"
            elif self.current_pose_index == 8:
                expected_front_leg = "right"
            result = SuryaNamaskarPose.ashwa_sanchalanasana(
                landmarks, expected_front_leg=expected_front_leg
            )
        
        elif "Parvatasana" in pose_name:
            result = SuryaNamaskarPose.parvatasana(landmarks)
        
        elif "Ashtanga Namaskara" in pose_name:
            result = SuryaNamaskarPose.ashtanga_namaskara(landmarks)
        
        elif "Bhujangasana" in pose_name:
            result = SuryaNamaskarPose.bhujangasana(landmarks)
        
        # Auto-advance logic
        should_advance = False
        if result and result["is_correct"]:
            self.hold_timer += 1
            if self.hold_timer >= self.required_hold_frames:
                should_advance = True
                self.hold_timer = 0
        else:
            self.hold_timer = 0
            
        return result, should_advance
    
    def advance_to_next_pose(self):
        
        """Move to next pose in sequence (wraps around)."""
        self.current_pose_index = (self.current_pose_index + 1) % len(self.POSE_NAMES)
        print(f"\n✓ ADVANCED TO: {self.get_current_pose_name()}")
        
    def reset_sequence(self):
        """Start over from the first pose."""
        self.current_pose_index = 0
        self.hold_timer = 0
        self.pose_state = {}
        print("\n✓ Sequence restarted from Pranamasana!")


# --------- Pose Checkers ---------
class SuryaNamaskarPose:
    @staticmethod
    def pranamasana(lm):
        """ 1 .Strict Pranamasana checker"""
        feedback = []
        score = 1.0
        
        left_wrist = lm[15]
        right_wrist = lm[16]
        left_shoulder = lm[11]
        right_shoulder = lm[12]
        
        # 1. Palms touching (4% tolerance)
        wrist_distance = dist(left_wrist, right_wrist)
        if wrist_distance > 0.04:
            feedback.append(f"❌ Palms NOT touching! Distance: {wrist_distance:.3f}")
            score -= 0.5
        
        # 2. Hands centered (6% tolerance)
        chest_center_x = (left_shoulder.x + right_shoulder.x) / 2
        wrist_mid_x = (left_wrist.x + right_wrist.x) / 2
        horizontal_deviation = abs(wrist_mid_x - chest_center_x)
        if horizontal_deviation > 0.06:
            feedback.append(f"❌ NOT centered! Deviation: {horizontal_deviation:.3f}")
            score -= 0.3
        
        # 3. Chest height (8% tolerance)
        chest_height_y = (left_shoulder.y + right_shoulder.y) / 2 + 0.05
        wrist_mid_y = (left_wrist.y + right_wrist.y) / 2
        vertical_deviation = abs(wrist_mid_y - chest_height_y)
        if vertical_deviation > 0.08:
            feedback.append(f"❌ Wrong height! Deviation: {vertical_deviation:.3f}")
            score -= 0.2
        
        score = max(0.0, min(1.0, score))
        is_correct = score > 0.85
        
        if is_correct:
            feedback = ["✓ PERFECT! Hold for 1.5 seconds..."]
        
        return {"score": score, "is_correct": is_correct, "feedback": feedback}
    
    @staticmethod
    def hastauttanasana(lm):
        """ 2. Hastauttanasana (Raised Arms Pose)"""
        feedback = []
        score = 1.0
        
        left_wrist = lm[15]
        right_wrist = lm[16]
        left_shoulder = lm[11]
        right_shoulder = lm[12]
        left_elbow = lm[13]
        right_elbow = lm[14]
        left_hip = lm[23]
        
        # 1. Arms straight (elbow angle > 160°)
        left_elbow_angle = angle(left_shoulder, left_elbow, left_wrist)
        right_elbow_angle = angle(right_shoulder, right_elbow, right_wrist)
        if left_elbow_angle < 160 or right_elbow_angle < 160:
            feedback.append(f"❌ Arms NOT straight! L={left_elbow_angle:.1f}°, R={right_elbow_angle:.1f}°")
            score -= 0.3
        
        # 2. Palms together/parallel (< 0.1 distance)
        wrist_distance = dist(left_wrist, right_wrist)
        if wrist_distance > 0.1:
            feedback.append(f"❌ Palms too far! Distance: {wrist_distance:.3f}")
            score -= 0.2
        
        # 3. Spine stretched (hip-shoulder-wrist angle > 160°)
        spine_angle = angle(left_hip, left_shoulder, left_wrist)
        if spine_angle < 160:
            feedback.append(f"❌ Spine NOT stretched! Angle: {spine_angle:.1f}°")
            score -= 0.3
        
        # 4. Arms overhead (wrists higher than shoulders)
        avg_wrist_y = (left_wrist.y + right_wrist.y) / 2
        avg_shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
        if avg_wrist_y >= avg_shoulder_y:
            feedback.append("❌ Arms NOT overhead!")
            score -= 0.2
        
        score = max(0.0, min(1.0, score))
        is_correct = score > 0.75
        
        if is_correct:
            feedback = ["✓ PERFECT! Hold the stretch..."]
        
        return {"score": score, "is_correct": is_correct, "feedback": feedback}
    
    @staticmethod
    def padahastasana(lm, pose_state):
        """
        3 Padahastasana (Hand to Foot Pose):
        - Measures forward bend angle
        - Tracks maximum bend achieved
        - Approves when person reaches their flexibility limit
        - Knees must be straight
        """
        feedback = []
        score = 1.0
        
        left_wrist = lm[15]
        right_wrist = lm[16]
        left_ankle = lm[27]
        right_ankle = lm[28]
        left_hip = lm[23]
        right_hip = lm[24]
        left_knee = lm[25]
        right_knee = lm[26]
        left_shoulder = lm[11]
        
        # 1. Knees straight (critical for hamstring stretch)
        left_knee_angle = angle(left_hip, left_knee, left_ankle)
        right_knee_angle = angle(right_hip, right_knee, right_ankle)
        if left_knee_angle < 170 or right_knee_angle < 170:
            feedback.append(f"❌ Knees NOT straight! L={left_knee_angle:.1f}°, R={right_knee_angle:.1f}°")
            score -= 0.3
        
        # 2. Forward bend angle (hip-shoulder-wrist)
        bend_angle = angle(left_hip, left_shoulder, left_wrist)
        
        # Track maximum bend angle
        if "max_bend_angle" not in pose_state:
            pose_state["max_bend_angle"] = bend_angle
            pose_state["stable_frames"] = 0
        else:
            if bend_angle < pose_state["max_bend_angle"] - 2:
                pose_state["max_bend_angle"] = bend_angle
                pose_state["stable_frames"] = 0
            else:
                pose_state["stable_frames"] += 1
        
        # 3. Hand-foot distance (flexibility measure)
        left_hand_foot_dist = dist(left_wrist, left_ankle)
        right_hand_foot_dist = dist(right_wrist, right_ankle)
        avg_distance = (left_hand_foot_dist + right_hand_foot_dist) / 2
        
        # 4. Check if reached max flexibility (no improvement for 30 frames)
        if pose_state["stable_frames"] >= 30:
            feedback.append(f"✓ Reached your max flexibility! Angle: {pose_state['max_bend_angle']:.1f}°")
            score = min(1.0, score + 0.2)
        else:
            feedback.append(f"↘ Keep bending deeper... Current: {bend_angle:.1f}°")
        
        # 5. Spine straight (not rounded)
        back_angle = angle(left_shoulder, left_hip, left_ankle)
        if back_angle > 100:
            feedback.append("❌ Round your back! Keep spine straight")
            score -= 0.2
        
        score = max(0.0, min(1.0, score))
        is_correct = score > 0.70
        
        return {"score": score, "is_correct": is_correct, "feedback": feedback}
    
    # @staticmethod
    # def ashwa_sanchalanasana(lm, expected_front_leg=None):
    #     """
    #     Ashwa Sanchalanasana (Equestrian Pose):
    #     - One leg forward (knee at ~90°), other leg back (knee on floor)
    #     - Gaze upward
    #     - Hips square to front
    #     - Back leg straight
    #     - expected_front_leg: 'left', 'right', or None (no side check)
    #     """
    #     feedback = []
    #     score = 1.0
        
    #     left_knee = lm[25]
    #     right_knee = lm[26]
        
    #     # Detect which leg is forward (more flexed & more forward in x)
    #     # Use knee y (higher = smaller y) as primary indicator
    #     if left_knee.y < right_knee.y:
    #         detected_front_leg = "left"
    #         forward_knee = left_knee
    #         forward_ankle = lm[27]
    #         back_knee = right_knee
    #         back_ankle = lm[28]
    #         forward_hip = lm[23]
    #         back_hip = lm[24]
    #     else:
    #         detected_front_leg = "right"
    #         forward_knee = right_knee
    #         forward_ankle = lm[28]
    #         back_knee = left_knee
    #         back_ankle = lm[27]
    #         forward_hip = lm[24]
    #         back_hip = lm[23]
        
    #     # 0. Check side requirement if specified
    #     if expected_front_leg is not None and detected_front_leg != expected_front_leg:
    #         feedback.append(f"❌ Wrong leg forward. Use your {expected_front_leg} leg in front.")
    #         # Heavy penalty; even if geometry is good, side must match
    #         score -= 0.5
        
    #     # 1. Forward knee at ~90° angle
    #     forward_knee_angle = angle(forward_hip, forward_knee, forward_ankle)
    #     if not (70 <= forward_knee_angle <= 110):
    #         feedback.append(
    #             f"❌ Front knee NOT at 90°. Angle: {forward_knee_angle:.1f}°"
    #         )
    #         score -= 0.25
        
    #     # 2. Back knee touching or near floor
    #     if back_knee.y < 0.8:
    #         feedback.append("❌ Back knee should rest on the floor.")
    #         score -= 0.25
        
    #     # 3. Gaze upward (head above shoulder line)
    #     nose = lm[0]
    #     left_shoulder = lm[11]
    #     right_shoulder = lm[12]
    #     shoulder_mid_y = (left_shoulder.y + right_shoulder.y) / 2
        
    #     if nose.y >= shoulder_mid_y:
    #         feedback.append("❌ Look up slightly (lift your gaze).")
    #         score -= 0.2
        
    #     # 4. Hips square (hip y-coordinates similar)
    #     hip_level_diff = abs(forward_hip.y - back_hip.y)
    #     if hip_level_diff > 0.1:
    #         feedback.append("❌ Keep hips level (don't tilt to one side).")
    #         score -= 0.2
        
    #     # 5. Back leg straight (knee angle > 160°)
    #     back_knee_angle = angle(back_hip, back_knee, back_ankle)
    #     if back_knee_angle < 160:
    #         feedback.append(f"❌ Straighten your back leg more. Angle: {back_knee_angle:.1f}°")
    #         score -= 0.1
        
    #     score = max(0.0, min(1.0, score))
    #     is_correct = score > 0.75
        
    #     if is_correct:
    #         side_text = "left" if detected_front_leg == "left" else "right"
    #         feedback = [f"✓ Good {side_text}-leg lunge. Hold and gaze up..."]
        
    #     return {"score": score, "is_correct": is_correct, "feedback": feedback}


    @staticmethod
    def ashwa_sanchalanasana(lm, expected_front_leg=None):
        """
        4 Ashwa Sanchalanasana (Equestrian Pose) - easier version:
        - One leg forward (knee roughly 70°–120°)
        - Back knee roughly on floor
        - Gaze upward
        - Hips roughly level
        - Back leg reasonably straight
        - expected_front_leg: 'left', 'right', or None (side check is soft)
        """
        feedback = []
        score = 1.0

        left_knee = lm[25]
        right_knee = lm[26]

        # Detect which leg is forward (smaller y = higher knee)
        if left_knee.y < right_knee.y:
            detected_front_leg = "left"
            forward_knee = left_knee
            forward_ankle = lm[27]
            back_knee = right_knee
            back_ankle = lm[28]
            forward_hip = lm[23]
            back_hip = lm[24]
        else:
            detected_front_leg = "right"
            forward_knee = right_knee
            forward_ankle = lm[28]
            back_knee = left_knee
            back_ankle = lm[27]
            forward_hip = lm[24]
            back_hip = lm[23]

        # 0. Side requirement = SOFT (reduced penalty, not auto-fail)
        if expected_front_leg is not None and detected_front_leg != expected_front_leg:
            feedback.append(f"⚠ Ideally put your {expected_front_leg} leg in front for this step.")
            score -= 0.2  # was 0.5 before

        # 1. Forward knee roughly at 90° (more forgiving: 60–130°)
        forward_knee_angle = angle(forward_hip, forward_knee, forward_ankle)
        if not (60 <= forward_knee_angle <= 130):
            feedback.append(
                f"❌ Front knee angle off. Aim for a deeper lunge. (Now: {forward_knee_angle:.1f}°)"
            )
            score -= 0.2

        # 2. Back knee near floor (but not exact)
        # Just require it to be lower (larger y) than front knee and near bottom
        if not (back_knee.y > forward_knee.y and back_knee.y > 0.6):
            feedback.append("⚠ Lower your back knee closer to the floor.")
            score -= 0.15

        # 3. Gaze upward (head slightly above shoulder line)
        nose = lm[0]
        left_shoulder = lm[11]
        right_shoulder = lm[12]
        shoulder_mid_y = (left_shoulder.y + right_shoulder.y) / 2
        if nose.y >= shoulder_mid_y + 0.02:  # allow a bit of tolerance
            feedback.append("⚠ Lift your gaze slightly upward.")
            score -= 0.1

        # 4. Hips roughly level (more tolerant)
        hip_level_diff = abs(forward_hip.y - back_hip.y)
        if hip_level_diff > 0.15:  # was 0.1
            feedback.append("⚠ Try to keep hips more level.")
            score -= 0.1

        # 5. Back leg reasonably straight (angle > 140° instead of 160°)
        back_knee_angle = angle(back_hip, back_knee, back_ankle)
        if back_knee_angle < 140:
            feedback.append(
                f"⚠ Straighten your back leg a bit more. (Now: {back_knee_angle:.1f}°)"
            )
            score -= 0.1

        # Final decision
        score = max(0.0, min(1.0, score))
        # Lower threshold: accept if score is above 0.6
        is_correct = score > 0.6

        if is_correct:
            side_text = "left" if detected_front_leg == "left" else "right"
            feedback = [f"✓ Good {side_text}-leg lunge. Hold and breathe..."]

        return {"score": score, "is_correct": is_correct, "feedback": feedback}


    @staticmethod
    def parvatasana(lm):
        """
        5 Parvatasana (Mountain / Downward Dog):
        - Inverted V shape
        - Hips highest point
        - Arms and legs straight
        - Head between arms
        """
        feedback = []
        score = 1.0
        
        left_wrist = lm[15]
        right_wrist = lm[16]
        left_ankle = lm[27]
        right_ankle = lm[28]
        left_hip = lm[23]
        right_hip = lm[24]
        left_knee = lm[25]
        right_knee = lm[26]
        left_shoulder = lm[11]
        right_shoulder = lm[12]
        nose = lm[0]
        
        # 1. Hips are highest point (smaller y than wrists and ankles)
        avg_hip_y = (left_hip.y + right_hip.y) / 2
        avg_wrist_y = (left_wrist.y + right_wrist.y) / 2
        avg_ankle_y = (left_ankle.y + right_ankle.y) / 2
        if not (avg_hip_y < avg_wrist_y and avg_hip_y < avg_ankle_y):
            feedback.append("❌ Lift your hips higher to form an inverted V.")
            score -= 0.3
        
        # 2. Arms straight: shoulder–elbow–wrist angle > 150°
        left_elbow = lm[13]
        right_elbow = lm[14]
        left_arm_angle = angle(left_shoulder, left_elbow, left_wrist)
        right_arm_angle = angle(right_shoulder, right_elbow, right_wrist)
        if left_arm_angle < 150 or right_arm_angle < 150:
            feedback.append(f"⚠ Straighten your arms more. L={left_arm_angle:.1f}°, R={right_arm_angle:.1f}°")
            score -= 0.2
        
        # 3. Legs straight: hip–knee–ankle angle > 160°
        left_leg_angle = angle(left_hip, left_knee, left_ankle)
        right_leg_angle = angle(right_hip, right_knee, right_ankle)
        if left_leg_angle < 160 or right_leg_angle < 160:
            feedback.append(f"⚠ Straighten your legs more. L={left_leg_angle:.1f}°, R={right_leg_angle:.1f}°")
            score -= 0.2
        
        # 4. Head between arms (nose x between wrists x’s)
        wrist_mid_x = (left_wrist.x + right_wrist.x) / 2
        if abs(nose.x - wrist_mid_x) > 0.08:
            feedback.append("⚠ Keep your head between your arms, gaze towards your legs.")
            score -= 0.15
        
        score = max(0.0, min(1.0, score))
        is_correct = score > 0.7
        
        if is_correct:
            feedback = ["✓ Good Mountain Pose. Hold and breathe out..."]
        
        return {"score": score, "is_correct": is_correct, "feedback": feedback}


    @staticmethod
    def ashtanga_namaskara(lm):
        """
        6 Ashtanga Namaskara (8-Point Pose):
        - Two feet, two knees, two hands, chest, and chin/forehead touching floor
        - Hips lifted (core engaged)
        - Shoulders over wrists
        """
        feedback = []
        score = 1.0
        
        # Landmark definitions
        left_wrist = lm[15]
        right_wrist = lm[16]
        left_knee = lm[25]
        right_knee = lm[26]
        left_ankle = lm[27]
        right_ankle = lm[28]
        left_hip = lm[23]
        right_hip = lm[24]
        nose = lm[0]
        left_shoulder = lm[11]
        right_shoulder = lm[12]
        left_elbow = lm[13]
        right_elbow = lm[14]
        
        # Approximate chest point (mid-shoulder)
        chest_y = (left_shoulder.y + right_shoulder.y) / 2
        
        # 1. Feet on floor (ankles low)
        avg_ankle_y = (left_ankle.y + right_ankle.y) / 2
        if avg_ankle_y < 0.75:  # Should be near bottom
            feedback.append("❌ Feet should touch the floor.")
            score -= 0.15
        
        # 2. Knees on floor (knees low)
        avg_knee_y = (left_knee.y + right_knee.y) / 2
        if avg_knee_y < 0.75:
            feedback.append("❌ Knees should touch the floor.")
            score -= 0.15
        
        # 3. Hands on floor (wrists low)
        avg_wrist_y = (left_wrist.y + right_wrist.y) / 2
        if avg_wrist_y < 0.7:
            feedback.append("❌ Hands should be flat on the floor.")
            score -= 0.15
        
        # 4. Chest on floor (low y)
        if chest_y < 0.65:
            feedback.append("❌ Lower your chest closer to the floor.")
            score -= 0.15
        
        # 5. Chin or forehead on floor (nose low)
        if nose.y < 0.65:
            feedback.append("❌ Lower your chin/forehead to the floor.")
            score -= 0.15
        
        # 6. Hips lifted (higher than chest)
        avg_hip_y = (left_hip.y + right_hip.y) / 2
        if not (avg_hip_y + 0.05 < chest_y):  # Hips should be visibly higher
            feedback.append("❌ Lift your hips (engage core, don't let belly touch).")
            score -= 0.15
        
        # 7. Shoulders over wrists (horizontal alignment)
        left_shoulder_wrist_dx = abs(left_shoulder.x - left_wrist.x)
        right_shoulder_wrist_dx = abs(right_shoulder.x - right_wrist.x)
        if left_shoulder_wrist_dx > 0.1 or right_shoulder_wrist_dx > 0.1:
            feedback.append("⚠ Keep shoulders directly over your wrists.")
            score -= 0.1
        
        # 8. Elbows close to body (not flared out)
        left_elbow_wrist_dx = abs(left_elbow.x - left_wrist.x)
        right_elbow_wrist_dx = abs(right_elbow.x - right_wrist.x)
        if left_elbow_wrist_dx > 0.15 or right_elbow_wrist_dx > 0.15:
            feedback.append("⚠ Keep elbows close to your body.")
            score -= 0.1
        
        score = max(0.0, min(1.0, score))
        is_correct = score > 0.70  # Slightly lower threshold for this complex pose
        
        if is_correct:
            feedback = ["✓ All 8 points touching! Hold and breathe..."]
        
        return {"score": score, "is_correct": is_correct, "feedback": feedback}


    @staticmethod
    def bhujangasana(lm):
        """
        7  Bhujangasana (Cobra Pose):
        - Lying prone, legs together, feet/heels touching
        - Chest lifted, shoulders back
        - Hips and legs on floor
        - Elbows close to body (not flared)
        - Head lifted, gaze slightly up
        """
        feedback = []
        score = 1.0
        
        # Landmark definitions
        left_wrist = lm[15]
        right_wrist = lm[16]
        left_elbow = lm[13]
        right_elbow = lm[14]
        left_shoulder = lm[11]
        right_shoulder = lm[12]
        left_hip = lm[23]
        right_hip = lm[24]
        left_knee = lm[25]
        right_knee = lm[26]
        left_ankle = lm[27]
        right_ankle = lm[28]
        nose = lm[0]
        
        # 1. Hips, knees, ankles on floor (low y)
        avg_hip_y = (left_hip.y + right_hip.y) / 2
        avg_knee_y = (left_knee.y + right_knee.y) / 2
        avg_ankle_y = (left_ankle.y + right_ankle.y) / 2
        if avg_hip_y < 0.75 or avg_knee_y < 0.75 or avg_ankle_y < 0.75:
            feedback.append("❌ Keep hips and legs on the floor.")
            score -= 0.3
        
        # 2. Chest lifted: shoulders higher than hips
        avg_shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
        if not (avg_shoulder_y + 0.1 < avg_hip_y):
            feedback.append("❌ Lift your chest higher (open the heart).")
            score -= 0.3
        
        # 3. Head lifted: nose above shoulder line
        if nose.y >= avg_shoulder_y:
            feedback.append("❌ Lift your head and gaze slightly up.")
            score -= 0.2
        
        # 4. Elbows close to torso (small horizontal elbow-wrist distance)
        left_elbow_wrist_dx = abs(left_elbow.x - left_wrist.x)
        right_elbow_wrist_dx = abs(right_elbow.x - right_wrist.x)
        if left_elbow_wrist_dx > 0.15 or right_elbow_wrist_dx > 0.15:
            feedback.append("❌ Keep elbows close to your torso, not flared.")
            score -= 0.2
        
        # 5. Heels/feet touching (ankles close together)
        ankle_distance = dist(left_ankle, right_ankle)
        if ankle_distance > 0.08:
            feedback.append("⚠ Keep your feet and heels lightly touching.")
            score -= 0.1
        
        # 6. Shoulders away from ears (relaxed, not shrugged)
        # Shoulder y should be much lower than nose y
        if not (avg_shoulder_y + 0.15 < nose.y):
            feedback.append("⚠ Relax your shoulders away from your ears.")
            score -= 0.1
        
        # 7. Palms flat on floor under shoulders (wrists roughly under shoulders)
        left_shoulder_wrist_dx = abs(left_shoulder.x - left_wrist.x)
        right_shoulder_wrist_dx = abs(right_shoulder.x - right_wrist.x)
        if left_shoulder_wrist_dx > 0.1 or right_shoulder_wrist_dx > 0.1:
            feedback.append("⚠ Position your palms directly under your shoulders.")
            score -= 0.1
        
        score = max(0.0, min(1.0, score))
        is_correct = score > 0.75
        
        if is_correct:
            feedback = ["✓ Excellent Cobra! Breathe deeply and hold..."]
        
        return {"score": score, "is_correct": is_correct, "feedback": feedback}

