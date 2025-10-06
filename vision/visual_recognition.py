"""
Visual Recognition Module
Object detection and image description using Vision-Language Models
"""
import cv2
import numpy as np
from typing import Optional, Dict, List
from PIL import Image
import requests
import base64
from io import BytesIO


class VisualRecognition:
    """
    Advanced visual recognition using:
    - LLaVA (Vision-Language Model) for image description
    - YOLO for object detection (optional)
    """
    
    def __init__(self, config_manager):
        self.config = config_manager
        
        # LLaVA configuration (via Ollama)
        self.ollama_url = self.config.get('models.ollama.base_url', 'http://localhost:11434')
        self.llava_model = self.config.get('models.llava.model', 'llava')
        
        # YOLO configuration (optional)
        self.yolo_model_path = self.config.get('models.yolo.model_path')
        self.yolo_model = None
    
    def load_yolo_model(self) -> bool:
        """Load YOLO object detection model"""
        try:
            from ultralytics import YOLO
            
            if self.yolo_model_path:
                self.yolo_model = YOLO(self.yolo_model_path)
            else:
                # Use default YOLOv8 nano model
                self.yolo_model = YOLO('yolov8n.pt')
            
            return True
        except Exception as e:
            print(f"Error loading YOLO model: {e}")
            return False
    
    def describe_image(self, image: np.ndarray, prompt: str = "Describe this image in detail") -> Optional[str]:
        """
        Describe an image using LLaVA vision-language model
        
        Args:
            image: Image as numpy array
            prompt: Prompt for the model
        
        Returns:
            Description text
        """
        try:
            # Convert image to base64
            pil_image = Image.fromarray(image)
            buffered = BytesIO()
            pil_image.save(buffered, format="PNG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode()
            
            # Call LLaVA via Ollama
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    'model': self.llava_model,
                    'prompt': prompt,
                    'images': [img_base64],
                    'stream': False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()['response']
            else:
                print(f"LLaVA error: {response.status_code}")
                return None
            
        except Exception as e:
            print(f"Error describing image: {e}")
            return None
    
    def detect_objects(self, image: np.ndarray, confidence: float = 0.5) -> List[Dict]:
        """
        Detect objects in image using YOLO
        
        Args:
            image: Image as numpy array
            confidence: Minimum confidence threshold
        
        Returns:
            List of detected objects with bounding boxes
        """
        if self.yolo_model is None:
            if not self.load_yolo_model():
                return []
        
        try:
            # Run detection
            results = self.yolo_model(image, conf=confidence)
            
            detections = []
            
            for result in results:
                boxes = result.boxes
                
                for box in boxes:
                    # Get box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    
                    # Get class and confidence
                    cls = int(box.cls[0])
                    conf = float(box.conf[0])
                    
                    # Get class name
                    class_name = self.yolo_model.names[cls]
                    
                    detections.append({
                        'class': class_name,
                        'confidence': conf,
                        'bbox': {
                            'x1': int(x1),
                            'y1': int(y1),
                            'x2': int(x2),
                            'y2': int(y2)
                        }
                    })
            
            return detections
        except Exception as e:
            print(f"Error detecting objects: {e}")
            return []
    
    def analyze_scene(self, image: np.ndarray) -> Dict:
        """
        Comprehensive scene analysis combining object detection and description
        
        Args:
            image: Image as numpy array
        
        Returns:
            Complete scene analysis
        """
        # Detect objects
        objects = self.detect_objects(image)
        
        # Generate description
        description = self.describe_image(image)
        
        # Count objects by class
        object_counts = {}
        for obj in objects:
            class_name = obj['class']
            object_counts[class_name] = object_counts.get(class_name, 0) + 1
        
        return {
            'description': description,
            'objects_detected': len(objects),
            'object_details': objects,
            'object_counts': object_counts
        }
    
    def answer_visual_question(self, image: np.ndarray, question: str) -> Optional[str]:
        """
        Answer a question about an image using LLaVA
        
        Args:
            image: Image as numpy array
            question: Question to answer
        
        Returns:
            Answer text
        """
        return self.describe_image(image, prompt=question)
    
    def compare_images(self, image1: np.ndarray, image2: np.ndarray) -> str:
        """
        Compare two images and describe differences
        
        Args:
            image1: First image
            image2: Second image
        
        Returns:
            Description of differences
        """
        # For now, use simple metrics
        # In production, could use LLaVA to describe both and compare
        
        try:
            # Calculate structural similarity
            from skimage.metrics import structural_similarity as ssim
            
            # Convert to grayscale
            gray1 = cv2.cvtColor(image1, cv2.COLOR_RGB2GRAY)
            gray2 = cv2.cvtColor(image2, cv2.COLOR_RGB2GRAY)
            
            # Resize to same dimensions if needed
            if gray1.shape != gray2.shape:
                gray2 = cv2.resize(gray2, (gray1.shape[1], gray1.shape[0]))
            
            # Compute SSIM
            similarity = ssim(gray1, gray2)
            
            if similarity > 0.95:
                return "The images are very similar"
            elif similarity > 0.7:
                return "The images have moderate differences"
            else:
                return "The images are quite different"
        except Exception as e:
            print(f"Error comparing images: {e}")
            return "Could not compare images"
    
    def identify_people(self, image: np.ndarray) -> List[Dict]:
        """
        Identify people in image
        Returns locations and count (not identification)
        
        Args:
            image: Image as numpy array
        
        Returns:
            List of person detections
        """
        objects = self.detect_objects(image)
        
        # Filter for people
        people = [obj for obj in objects if obj['class'] == 'person']
        
        return people
