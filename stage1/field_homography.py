#maps the image data into a 2d homography
#Specifically builds the field's representation for player and ball to be mapped onto.

import cv2
import baseballcv
from baseballcv.functions import LoadTools
from ultralytics import YOLO

def field_mapping(video):
    # This function would implement the full field mapping logic
    bases, mound, valid = get_ref_points


"""Finds the mound and bases"""
def get_ref_points(video):
    #load base detection model
    load_tools = LoadTools()
    model_path = load_tools.load_model("base_detector")
    
    model = YOLO(model_path)
    
    # Open the video file
    cap = cv2.VideoCapture(video)
    
    # Initialize variables to store reference points
    bases_points = []
    mound_point = None
    
    # Read first few frames to detect bases and mound
    frame_count = 0
    max_frames = 30  # Check first 30 frames for base detection
    bases_detected = False
    
    while cap.isOpened() and frame_count < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
            
        # Run object detection on the frame
        results = model(frame)
        
        # Process detection results
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                # Check for base detections (assuming bases are detected with class IDs 0,1,2 for 1st, 2nd, 3rd base)
                # and mound detection (assuming class ID 3 for mound)
                for box in boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    
                    # Only consider high-confidence detections
                    if confidence > 0.5:  
                        if class_id in [0, 1, 2]:  # Base classes (1st, 2nd, 3rd base)
                            # Get bounding box coordinates for the base
                            x1, y1, x2, y2 = map(int, box.xyxy[0])
                            # Calculate center point of the base
                            center_x = (x1 + x2) // 2
                            center_y = (y1 + y2) // 2
                            
                            bases_points.append((center_x, center_y))
                            bases_detected = True
                            
                        elif class_id == 3:  # Mound class
                            # Get bounding box coordinates for the mound
                            x1, y1, x2, y2 = map(int, box.xyxy[0])
                            # Calculate center point of the mound
                            center_x = (x1 + x2) // 2
                            center_y = (y1 + y2) // 2
                            
                            mound_point = (center_x, center_y)
        
        frame_count += 1
    
    cap.release()
    
    # If bases were detected, return reference points
    if bases_detected and len(bases_points) >= 3:
        return {
            'bases': bases_points,
            'mound': mound_point,
            'valid': True
        }
    else:
        # Return invalid if bases not found in first few frames
        return {
            'bases': None,
            'mound': None,
            'valid': False
        }


def clip_video_if_needed(video_path, output_path):
    """
    Clip video if at any point the bases are not in frame.
    This function should be called after detecting bases to determine 
    if clipping is necessary.
    """
    # Load base detection model
    load_tools = LoadTools()
    model_path = load_tools.load_model("base_detector")
    model = YOLO(model_path)
    
    # Open the video file
    cap = cv2.VideoCapture(video_path)
    
    # Get video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # Create VideoWriter for output
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    frame_count = 0
    bases_in_frame = True
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        # Run object detection on the frame
        results = model(frame)
        
        # Check if bases are in frame
        base_found = False
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    
                    # Only consider high-confidence detections
                    if confidence > 0.5 and class_id in [0, 1, 2]:  
                        base_found = True
                        break
        
        # If bases are not found in this frame and they were previously in frame,
        # stop the video (clip it)
        if not base_found and bases_in_frame:
            print(f"Bases no longer in frame at frame {frame_count}")
            bases_in_frame = False
            # Continue processing to complete the video but don't write frames
        elif base_found:
            bases_in_frame = True
            
        # Write frame if bases were previously in frame (or we're just starting)
        if bases_in_frame:
            out.write(frame)
        
        frame_count += 1
    
    cap.release()
    out.release()
    
    print(f"Processed {frame_count} frames. Video clipped if needed.")