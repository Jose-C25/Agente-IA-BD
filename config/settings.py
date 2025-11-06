from pathlib import Path
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "empresa.db")

# Configuración para HF Inference API
HF_API_KEY = "HF KEY DESCARTADA"
HF_MODEL = "google/flan-t5-large"  # Modelo de IA
HF_API_URL = f"https://api-inference.huggingface.co/models/{HF_MODEL}"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
STREAMLIT_PORT = 8501