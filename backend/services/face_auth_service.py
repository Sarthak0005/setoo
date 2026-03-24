"""
Face authentication service using InsightFace.
Handles face detection, encoding extraction, and face comparison.
"""

import cv2
import numpy as np
import insightface
import base64
from io import BytesIO
from PIL import Image
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


class FaceAuthService:
    """Service for face-based authentication using InsightFace."""

    def __init__(self):
        """Initialize the face recognition model."""
        try:
            self.model = insightface.app.FaceAnalysis(
                name=settings.INSIGHTFACE_MODEL,
                providers=['CPUProvider']
            )
            self.model.prepare(ctx_id=0, det_size=(640, 480))
            logger.info("InsightFace model initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize InsightFace model: {e}")
            raise

    def extract_face_encoding(self, image_data):
        """
        Extract face encoding from image data.
        
        Args:
            image_data (str): Base64 encoded image or file path
            
        Returns:
            np.ndarray: Face embedding (512-dimensional vector) or None
        """
        try:
            # Decode image
            image = self._decode_image(image_data)
            if image is None:
                logger.warning("Failed to decode image")
                return None

            # Detect faces
            faces = self.model.get(image)
            
            if not faces:
                logger.warning("No face detected in image")
                return None

            if len(faces) > 1:
                logger.warning(f"Multiple faces detected ({len(faces)}), using the largest")
                # Use the face with the largest bounding box
                faces = sorted(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]), reverse=True)

            # Extract embedding from the first (or largest) face
            face = faces[0]
            embedding = face.embedding
            
            logger.debug(f"Face encoding extracted successfully. Shape: {embedding.shape}")
            return embedding

        except Exception as e:
            logger.error(f"Error extracting face encoding: {e}")
            return None

    def compute_face_distance(self, encoding1, encoding2):
        """
        Compute the cosine distance between two face encodings.
        Cosine distance works better for normalized embeddings.
        Returns a value between 0 (identical) and 2 (opposite).
        
        Args:
            encoding1 (np.ndarray): First face encoding
            encoding2 (np.ndarray): Second face encoding
            
        Returns:
            float: Cosine distance between the two encodings
        """
        # Normalize the vectors
        norm1 = encoding1 / (np.linalg.norm(encoding1) + 1e-8)
        norm2 = encoding2 / (np.linalg.norm(encoding2) + 1e-8)
        
        # Compute cosine distance: 1 - cosine_similarity
        # Lower values = more similar (0 = identical, 2 = opposite)
        cosine_similarity = np.dot(norm1, norm2)
        cosine_distance = 1 - cosine_similarity
        
        return cosine_distance

    def serialize_encoding(self, encoding):
        """
        Serialize numpy array to binary format for database storage.
        
        Args:
            encoding (np.ndarray): Face encoding array
            
        Returns:
            bytes: Serialized encoding
        """
        return encoding.astype(np.float32).tobytes()

    def deserialize_encoding(self, encoding_bytes):
        """
        Deserialize binary data to numpy array.
        
        Args:
            encoding_bytes (bytes): Serialized encoding
            
        Returns:
            np.ndarray: Face encoding array
        """
        return np.frombuffer(encoding_bytes, dtype=np.float32)

    def _decode_image(self, image_data):
        """
        Decode image from various formats.
        
        Args:
            image_data (str): Base64 encoded image
            
        Returns:
            np.ndarray: Image array in BGR format or None
        """
        try:
            # Try to decode as base64
            try:
                if isinstance(image_data, str):
                    # Remove data URI prefix if present
                    if image_data.startswith('data:image'):
                        image_data = image_data.split(',')[1]
                    
                    image_bytes = base64.b64decode(image_data)
                    image = Image.open(BytesIO(image_bytes))
                else:
                    image = Image.open(BytesIO(image_data))

                # Convert PIL Image to numpy array
                image_array = np.array(image)
                
                # Convert RGB to BGR if needed
                if len(image_array.shape) == 3 and image_array.shape[2] == 3:
                    image_array = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
                
                return image_array
            except Exception as e:
                logger.debug(f"Failed to decode as base64: {e}")
                return None

        except Exception as e:
            logger.error(f"Error decoding image: {e}")
            return None

    @staticmethod
    def is_face_similar(encoding1, encoding2, threshold=0.5):
        """
        Check if two face encodings are similar within the threshold.
        
        Args:
            encoding1 (np.ndarray): First face encoding
            encoding2 (np.ndarray): Second face encoding
            threshold (float): Similarity threshold (default: 0.5)
            
        Returns:
            bool: True if faces are similar
        """
        distance = np.linalg.norm(encoding1 - encoding2)
        return distance < threshold
