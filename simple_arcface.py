import os
import cv2
import numpy as np

from insightface.app import FaceAnalysis
from sklearn.metrics.pairwise import cosine_similarity

class SimpleArcFace:
    def __init__(self):
        self.app = FaceAnalysis()
        self.app.prepare(ctx_id=-1)  # CPU
        self.known_embeddings = []
        self.known_names = []

    def load_encoding_images(self, folder_path):

        self.known_embeddings = []
        self.known_names = []

        for student_name in os.listdir(folder_path):

            student_folder = os.path.join(folder_path, student_name)

            if not os.path.isdir(student_folder):
                continue

            

            for image_name in os.listdir(student_folder):

                if not image_name.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue

                image_path = os.path.join(student_folder, image_name)

                img = cv2.imread(image_path)

                if img is None:
                    continue

                faces = self.app.get(img)

                if len(faces) == 0:
                    print(f"No face found in {image_path}")
                    continue

                embedding = faces[0].embedding
                embedding = embedding / np.linalg.norm(embedding)
                self.known_embeddings.append(embedding)
                self.known_names.append(student_name)

                print(f"Loaded encoding for {student_name} -> {image_name}")

            
               

                

    def detect_known_faces(self, frame):

        faces = self.app.get(frame)

        boxes = []
        names = []
        scores = []

        for face in faces:

            embedding = face.embedding
            embedding = embedding / np.linalg.norm(embedding)

            similarities = cosine_similarity(
                [embedding],
                self.known_embeddings
            )[0]

            best_match_index = np.argmax(similarities)

            best_score = similarities[best_match_index]

            if best_score > 0.6:
                names.append(self.known_names[best_match_index])
            else:
                names.append("Unknown")

            boxes.append(face.bbox.astype(int))
            scores.append(best_score)

            print(f"Detected face for {names[-1]} with confidence {best_score:.2f}")

        return boxes, names, scores