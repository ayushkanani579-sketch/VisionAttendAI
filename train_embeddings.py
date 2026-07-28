import os 
import pickle

from models.simple_arcface import SimpleArcFace

data_path="dataset"
embeddings_path="embeddings/embeddings.pkl"

def train_embeddings():

    arcface = SimpleArcFace()
    
    arcface.load_encoding_images(data_path)



    data = {
        "names": arcface.known_names,
        "embeddings": arcface.known_embeddings
    }

    os.makedirs("embeddings", exist_ok=True)

    with open(embeddings_path, "wb") as f:
        pickle.dump(data, f)

    print("Embeddings saved successfully!")

if __name__ == "__main__":
    train_embeddings()

