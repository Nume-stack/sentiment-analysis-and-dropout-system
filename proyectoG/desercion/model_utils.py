from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline

# Ruta del modelo guardado
MODEL_PATH = "ml_models/sentiment_model2"

# Función para cargar el modelo y tokenizer
def cargar_modelo():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH, from_tf=True)
    sentiment_analyzer = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)
    return sentiment_analyzer

# Cargar una vez el analizador para usar en todas las vistas
sentiment_analyzer = cargar_modelo()
