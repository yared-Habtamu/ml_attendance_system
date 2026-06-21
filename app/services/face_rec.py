import os
import cv2
import numpy as np
import face_recognition
import logging

from app.config import FACE_SIMILARITY_THRESHOLD

logger = logging.getLogger(__name__)

def load_image_from_bytes(image_bytes: bytes) -> np.ndarray:
    """
    Decodes image bytes into an OpenCV BGR image.
    """
    nparr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Invalid image file format")
    return image

def process_and_resize_image(image: np.ndarray, max_width: int = 600) -> np.ndarray:
    """
    Downscales image to keep processing time fast on CPU.
    Converts image from BGR (OpenCV) to RGB (face_recognition).
    """
    h, w = image.shape[:2]
    if w > max_width:
        scale = max_width / w
        new_w = max_width
        new_h = int(h * scale)
        image = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    # Convert BGR to RGB
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    return rgb_image

def get_face_encodings(image_bytes: bytes) -> list[np.ndarray]:
    """
    Processes an image from bytes and extracts all facial encodings.
    """
    image = load_image_from_bytes(image_bytes)
    rgb_image = process_and_resize_image(image)
    
    # Detect face locations using HOG (CPU-friendly)
    face_locations = face_recognition.face_locations(rgb_image, model="hog")
    
    # Extract encodings
    encodings = face_recognition.face_encodings(rgb_image, face_locations)
    return encodings

def register_face_profile(image_bytes_list: list[bytes], student_id: str, encodings_dir: str, uploads_dir: str) -> tuple[str, str]:
    """
    Takes a list of image bytes, detects faces, averages their 128D encodings, 
    and saves both the encoding (.npy) and reference selfie (.jpg).
    Returns the file paths (encoding_path, image_path) relative to static.
    """
    if not image_bytes_list:
        raise ValueError("No images provided for registration")

    valid_encodings = []
    reference_image_bytes = None

    for i, img_bytes in enumerate(image_bytes_list):
        encodings = get_face_encodings(img_bytes)
        if len(encodings) == 0:
            raise ValueError(f"No face detected in image {i+1}")
        elif len(encodings) > 1:
            raise ValueError(f"Multiple faces detected in image {i+1}. Please ensure only one person is in frame.")
        
        valid_encodings.append(encodings[0])
        if i == 0:
            reference_image_bytes = img_bytes

    # Average the encodings to build a robust profile
    avg_encoding = np.mean(valid_encodings, axis=0)

    # Save encoding
    enc_filename = f"{student_id}.npy"
    enc_path = os.path.join(encodings_dir, enc_filename)
    np.save(enc_path, avg_encoding)

    # Save reference image
    img_filename = f"{student_id}.jpg"
    img_path = os.path.join(uploads_dir, img_filename)
    with open(img_path, "wb") as f:
        f.write(reference_image_bytes)

    # Return paths relative to static directory for easier template serving
    rel_enc_path = os.path.join("encodings", enc_filename)
    rel_img_path = os.path.join("uploads", img_filename)
    return rel_enc_path, rel_img_path

def verify_face(uploaded_image_bytes: bytes, registered_encoding_abs_path: str) -> tuple[bool, float]:
    """
    Compares the face in the uploaded image against the registered encoding file.
    Returns (is_match, distance).
    """
    if not os.path.exists(registered_encoding_abs_path):
        raise FileNotFoundError("Registered face profile encoding file not found")

    # Load registered encoding
    registered_encoding = np.load(registered_encoding_abs_path)

    # Get uploaded image encodings
    uploaded_encodings = get_face_encodings(uploaded_image_bytes)
    if len(uploaded_encodings) == 0:
        raise ValueError("No face detected in the submitted photo.")
    elif len(uploaded_encodings) > 1:
        raise ValueError("Multiple faces detected in the photo. Please ensure only you are visible.")

    uploaded_encoding = uploaded_encodings[0]

    # Calculate distance (lower distance means higher similarity)
    distance = face_recognition.face_distance([registered_encoding], uploaded_encoding)[0]
    is_match = bool(distance <= FACE_SIMILARITY_THRESHOLD)

    return is_match, float(distance)
