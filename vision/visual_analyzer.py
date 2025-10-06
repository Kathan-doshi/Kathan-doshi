"""
Visual Analyzer for Yui AI Companion

Provides image and video analysis capabilities including object detection,
OCR, scene description, and visual understanding.
"""

import asyncio
import logging
import os
import time
from typing import Dict, List, Optional, Any, Tuple

import cv2
import numpy as np
import pytesseract
from PIL import Image

class VisualAnalyzer:
    """
    Visual Analyzer for image and video understanding

    Handles object detection, OCR, scene analysis, and visual descriptions.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("Visual_Analyzer")

        # Vision model configuration
        self.vision_provider = config["models"]["vision"]["provider"]
        self.vision_model = config["models"]["vision"]["model"]

        # OCR configuration
        self.tesseract_config = '--oem 3 --psm 6'  # Default OCR settings

        # Object detection setup (placeholder for YOLO or similar)
        self.object_detector = None
        self.detection_confidence = 0.5

        # Scene analysis cache
        self.scene_cache = {}
        self.cache_expiry = 300  # 5 minutes

    def describe_image(self, image_path: str) -> Optional[str]:
        """
        Generate a description of an image

        Args:
            image_path: Path to image file

        Returns:
            Image description or None if failed
        """
        try:
            if not os.path.exists(image_path):
                self.logger.error(f"Image file not found: {image_path}")
                return None

            # Load and preprocess image
            image = cv2.imread(image_path)
            if image is None:
                self.logger.error("Failed to load image")
                return None

            # For now, use a simple analysis
            # In production, this would use LLaVA or similar vision-language model
            description = self._analyze_image_simple(image)

            return description

        except Exception as e:
            self.logger.error(f"Error describing image: {e}")
            return None

    def _analyze_image_simple(self, image: np.ndarray) -> str:
        """
        Simple image analysis (placeholder for vision model)

        Args:
            image: Image as numpy array

        Returns:
            Simple description
        """
        try:
            # Get image dimensions
            height, width = image.shape[:2]

            # Detect colors (dominant colors)
            colors = self._get_dominant_colors(image)

            # Detect objects (simple shape detection for now)
            objects = self._detect_objects_simple(image)

            # Basic scene analysis
            description_parts = []

            if colors:
                color_names = [color["name"] for color in colors[:3]]
                description_parts.append(f"featuring {', '.join(color_names)} colors")

            if objects:
                object_names = list(objects.keys())[:3]
                description_parts.append(f"containing {', '.join(object_names)}")

            # Brightness analysis
            brightness = self._analyze_brightness(image)
            if brightness == "dark":
                description_parts.append("in a dark setting")
            elif brightness == "bright":
                description_parts.append("in a bright setting")

            if description_parts:
                return f"An image {', '.join(description_parts)}"
            else:
                return "An image that I can see but cannot fully describe yet"

        except Exception as e:
            self.logger.error(f"Error in simple image analysis: {e}")
            return "An image that I can see"

    def _get_dominant_colors(self, image: np.ndarray, num_colors: int = 3) -> List[Dict[str, Any]]:
        """
        Get dominant colors in an image

        Args:
            image: Image as numpy array
            num_colors: Number of dominant colors to return

        Returns:
            List of dominant color information
        """
        try:
            # Reshape image to list of pixels
            pixels = image.reshape(-1, 3)

            # Simple color quantization (replace with k-means for better results)
            from scipy.cluster.vq import kmeans, vq

            # Get 5 clusters
            centroids, _ = kmeans(pixels.astype(float), 5)

            # Map pixels to clusters
            codes, _ = vq(pixels.astype(float), centroids)

            # Count frequency of each cluster
            unique_codes, counts = np.unique(codes, return_counts=True)

            # Sort by frequency
            sorted_indices = np.argsort(-counts)
            top_colors = centroids[sorted_indices[:num_colors]]

            # Convert to color names (simplified)
            color_names = []
            for color in top_colors:
                color_names.append(self._rgb_to_color_name(color))

            colors = []
            for i, (color, name) in enumerate(zip(top_colors, color_names)):
                colors.append({
                    "rgb": color.tolist(),
                    "name": name,
                    "frequency": counts[sorted_indices[i]] / len(pixels)
                })

            return colors

        except Exception as e:
            self.logger.error(f"Error getting dominant colors: {e}")
            return []

    def _rgb_to_color_name(self, rgb: np.ndarray) -> str:
        """
        Convert RGB values to color name (simplified)

        Args:
            rgb: RGB color values

        Returns:
            Color name
        """
        r, g, b = rgb

        # Simple color classification
        if r > 200 and g > 200 and b < 50:
            return "yellow"
        elif r > 200 and g < 50 and b < 50:
            return "red"
        elif r < 50 and g > 200 and b < 50:
            return "green"
        elif r < 50 and g < 50 and b > 200:
            return "blue"
        elif r > 150 and g > 100 and b > 50:
            return "orange"
        elif r < 100 and g < 100 and b < 100:
            return "black"
        elif r > 200 and g > 200 and b > 200:
            return "white"
        else:
            return "mixed"

    def _detect_objects_simple(self, image: np.ndarray) -> Dict[str, int]:
        """
        Simple object detection (placeholder for actual model)

        Args:
            image: Image as numpy array

        Returns:
            Dictionary of detected objects and counts
        """
        # This is a placeholder - in production you'd use YOLO, SSD, or similar
        objects = {}

        # Convert to grayscale for edge detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)

        # Find contours (simple shape detection)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 1000:  # Filter small contours
                # Classify shape based on contour properties
                perimeter = cv2.arcLength(contour, True)
                if perimeter > 0:
                    circularity = 4 * np.pi * area / (perimeter * perimeter)
                    if circularity > 0.8:
                        objects["circle"] = objects.get("circle", 0) + 1
                    elif len(contour) < 6:
                        objects["triangle"] = objects.get("triangle", 0) + 1
                    else:
                        objects["rectangle"] = objects.get("rectangle", 0) + 1

        return objects

    def _analyze_brightness(self, image: np.ndarray) -> str:
        """
        Analyze image brightness

        Args:
            image: Image as numpy array

        Returns:
            Brightness classification
        """
        try:
            # Convert to grayscale and calculate average brightness
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            avg_brightness = np.mean(gray)

            if avg_brightness < 80:
                return "dark"
            elif avg_brightness > 180:
                return "bright"
            else:
                return "normal"

        except Exception as e:
            self.logger.error(f"Error analyzing brightness: {e}")
            return "normal"

    def extract_text_ocr(self, image_path: str) -> Optional[str]:
        """
        Extract text from image using OCR

        Args:
            image_path: Path to image file

        Returns:
            Extracted text or None if failed
        """
        try:
            if not os.path.exists(image_path):
                self.logger.error(f"Image file not found: {image_path}")
                return None

            # Load image with PIL for OCR
            image = Image.open(image_path)

            # Extract text using Tesseract
            text = pytesseract.image_to_string(image, config=self.tesseract_config)

            if text.strip():
                self.logger.info(f"OCR extracted: {len(text)} characters")
                return text.strip()
            else:
                return None

        except Exception as e:
            self.logger.error(f"Error in OCR: {e}")
            return None

    def detect_objects(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Detect objects in an image

        Args:
            image_path: Path to image file

        Returns:
            List of detected objects with bounding boxes
        """
        try:
            if not os.path.exists(image_path):
                self.logger.error(f"Image file not found: {image_path}")
                return []

            image = cv2.imread(image_path)
            if image is None:
                self.logger.error("Failed to load image for object detection")
                return []

            # Placeholder for actual object detection
            # In production, this would use YOLO, Faster R-CNN, or similar

            # For now, return simple shape-based detection
            objects = []

            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            for i, contour in enumerate(contours):
                area = cv2.contourArea(contour)
                if area > 1000:
                    x, y, w, h = cv2.boundingRect(contour)

                    objects.append({
                        "id": i,
                        "label": "unknown_object",
                        "confidence": 0.7,
                        "bbox": [x, y, w, h],
                        "area": area
                    })

            return objects

        except Exception as e:
            self.logger.error(f"Error in object detection: {e}")
            return []

    def analyze_video(self, video_path: str, sample_rate: int = 30) -> Dict[str, Any]:
        """
        Analyze a video file

        Args:
            video_path: Path to video file
            sample_rate: Sample every Nth frame

        Returns:
            Video analysis results
        """
        try:
            if not os.path.exists(video_path):
                self.logger.error(f"Video file not found: {video_path}")
                return {"error": "Video file not found"}

            cap = cv2.VideoCapture(video_path)

            if not cap.isOpened():
                return {"error": "Failed to open video file"}

            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = frame_count / fps if fps > 0 else 0

            analysis = {
                "duration": duration,
                "fps": fps,
                "frame_count": frame_count,
                "resolution": (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                              int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))),
                "scenes": [],
                "objects": [],
                "motion_level": 0.0
            }

            # Analyze frames at sample rate
            frame_idx = 0
            prev_frame = None

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                if frame_idx % sample_rate == 0:
                    # Analyze this frame
                    frame_analysis = self._analyze_frame(frame)

                    # Calculate motion if we have previous frame
                    if prev_frame is not None:
                        motion = self._calculate_frame_motion(prev_frame, frame)
                        analysis["motion_level"] += motion

                    prev_frame = frame.copy()
                    analysis["scenes"].append(frame_analysis)

                frame_idx += 1

            cap.release()

            # Average motion level
            if analysis["scenes"]:
                analysis["motion_level"] /= len(analysis["scenes"])

            # Aggregate object counts
            object_counts = {}
            for scene in analysis["scenes"]:
                for obj in scene.get("objects", []):
                    label = obj.get("label", "unknown")
                    object_counts[label] = object_counts.get(label, 0) + 1

            analysis["object_counts"] = object_counts

            return analysis

        except Exception as e:
            self.logger.error(f"Error analyzing video: {e}")
            return {"error": str(e)}

    def _analyze_frame(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        Analyze a single video frame

        Args:
            frame: Video frame as numpy array

        Returns:
            Frame analysis results
        """
        return {
            "brightness": self._analyze_brightness(frame),
            "colors": self._get_dominant_colors(frame, 2),
            "objects": self._detect_objects_simple(frame),
            "timestamp": time.time()
        }

    def _calculate_frame_motion(self, prev_frame: np.ndarray, current_frame: np.ndarray) -> float:
        """
        Calculate motion between two frames

        Args:
            prev_frame: Previous frame
            current_frame: Current frame

        Returns:
            Motion level (0.0 to 1.0)
        """
        try:
            # Convert to grayscale
            prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
            current_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)

            # Calculate absolute difference
            frame_diff = cv2.absdiff(prev_gray, current_gray)

            # Calculate motion level
            changed_pixels = np.sum(frame_diff > 30)
            total_pixels = frame_diff.size

            return min(changed_pixels / total_pixels, 1.0)

        except Exception as e:
            self.logger.error(f"Error calculating frame motion: {e}")
            return 0.0

    def find_similar_images(self, query_image_path: str, image_directory: str) -> List[Dict[str, Any]]:
        """
        Find similar images in a directory

        Args:
            query_image_path: Path to query image
            image_directory: Directory to search in

        Returns:
            List of similar images with similarity scores
        """
        try:
            if not os.path.exists(query_image_path):
                return []

            query_image = cv2.imread(query_image_path)
            if query_image is None:
                return []

            # Get query image features (simplified)
            query_features = self._extract_image_features(query_image)

            similar_images = []

            # Search through directory
            for filename in os.listdir(image_directory):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                    image_path = os.path.join(image_directory, filename)

                    try:
                        image = cv2.imread(image_path)
                        if image is not None:
                            features = self._extract_image_features(image)

                            # Calculate similarity (simplified)
                            similarity = self._calculate_similarity(query_features, features)

                            if similarity > 0.5:  # Threshold for similarity
                                similar_images.append({
                                    "path": image_path,
                                    "filename": filename,
                                    "similarity": similarity
                                })

                    except Exception as e:
                        self.logger.debug(f"Error processing {filename}: {e}")
                        continue

            # Sort by similarity
            similar_images.sort(key=lambda x: x["similarity"], reverse=True)

            return similar_images[:10]  # Return top 10

        except Exception as e:
            self.logger.error(f"Error finding similar images: {e}")
            return []

    def _extract_image_features(self, image: np.ndarray) -> np.ndarray:
        """
        Extract features from an image (simplified)

        Args:
            image: Image as numpy array

        Returns:
            Feature vector
        """
        try:
            # Resize to standard size
            resized = cv2.resize(image, (64, 64))

            # Convert to grayscale
            gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

            # Flatten to feature vector
            features = gray.flatten().astype(np.float32)

            # Normalize
            features = features / np.linalg.norm(features)

            return features

        except Exception as e:
            self.logger.error(f"Error extracting features: {e}")
            return np.array([])

    def _calculate_similarity(self, features1: np.ndarray, features2: np.ndarray) -> float:
        """
        Calculate similarity between two feature vectors

        Args:
            features1: First feature vector
            features2: Second feature vector

        Returns:
            Similarity score (0.0 to 1.0)
        """
        try:
            if len(features1) == 0 or len(features2) == 0:
                return 0.0

            # Cosine similarity
            dot_product = np.dot(features1, features2)
            norm1 = np.linalg.norm(features1)
            norm2 = np.linalg.norm(features2)

            if norm1 == 0 or norm2 == 0:
                return 0.0

            similarity = dot_product / (norm1 * norm2)
            return max(0.0, min(1.0, similarity))

        except Exception as e:
            self.logger.error(f"Error calculating similarity: {e}")
            return 0.0

    def generate_image_caption(self, image_path: str) -> Optional[str]:
        """
        Generate a caption for an image

        Args:
            image_path: Path to image file

        Returns:
            Image caption or None if failed
        """
        try:
            # For now, use the same as describe_image
            # In production, this might use a different model or approach
            return self.describe_image(image_path)

        except Exception as e:
            self.logger.error(f"Error generating caption: {e}")
            return None

    def analyze_screen_region(self, x: int, y: int, width: int, height: int) -> Dict[str, Any]:
        """
        Analyze a specific region of the screen

        Args:
            x, y: Region coordinates
            width, height: Region size

        Returns:
            Region analysis results
        """
        try:
            # Take screenshot of region
            screenshot = pyautogui.screenshot(region=(x, y, width, height))

            # Convert to numpy array
            image = np.array(screenshot)
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            # Analyze the region
            analysis = {
                "region": (x, y, width, height),
                "description": self._analyze_image_simple(image),
                "brightness": self._analyze_brightness(image),
                "dominant_colors": self._get_dominant_colors(image, 3),
                "objects": self._detect_objects_simple(image),
                "text_content": self._extract_text_from_region(image),
                "timestamp": time.time()
            }

            return analysis

        except Exception as e:
            self.logger.error(f"Error analyzing screen region: {e}")
            return {"error": str(e)}

    def _extract_text_from_region(self, image: np.ndarray) -> Optional[str]:
        """
        Extract text from a screen region

        Args:
            image: Region image as numpy array

        Returns:
            Extracted text or None
        """
        try:
            # Convert to PIL Image
            pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))

            # Extract text
            text = pytesseract.image_to_string(pil_image, config=self.tesseract_config)

            return text.strip() if text.strip() else None

        except Exception as e:
            self.logger.error(f"Error extracting text from region: {e}")
            return None