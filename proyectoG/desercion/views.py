import matplotlib
matplotlib.use('Agg')  # Cambiar el backend a uno sin GUI

import io
from django.shortcuts import render
from sklearn.metrics import mean_squared_error
from transformers import pipeline
import pandas as pd 
from django.shortcuts import render, redirect
from .models import ComentarioCSV
from django.http import JsonResponse
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
from io import BytesIO
import numpy as np
import base64
from .model_utils import sentiment_analyzer

#analizador_sentimientos = pipeline("sentiment-analysis", model="nlptown/bert-base-multilingual-uncased-sentiment")

# Crear tu vista inicial
def helloworld(request):
    return render(request, 'subir_archivo.html')

# Función personalizada para calcular el error cuadrático medio (MSE)
def custom_mse(y_true, y_pred):
    return np.mean((y_true - y_pred) ** 2)


def subir_archivo(request):

    if request.method == 'POST' and request.FILES['archivo_comentarios']:
        archivo = request.FILES['archivo_comentarios']
        df = pd.read_excel(archivo)
        comentarios = df['Comentarios'].tolist() if 'Comentarios' in df.columns else []

        bueno = 0
        regular = 0
        malo = 0


        # Clasificacion de los comentarios
        for comentario in comentarios:
            resultado = sentiment_analyzer(comentario)
            label = resultado[0]['label']

            if label == 'LABEL_0':  # Malo
                malo += 1
            elif label == 'LABEL_1':  # Regular
                regular += 1
            elif label == 'LABEL_2':  # Bueno
                bueno += 1
        
        total = bueno + regular + malo
        data = {
            'bueno': (bueno / total) * 100 if total > 0 else 0,
            'regular': (regular / total) * 100 if total > 0 else 0,
            'malo': (malo / total) * 100 if total > 0 else 0
        }

        return JsonResponse(data)  # Retornar el JSON con los resultados para el gráfico
    return render(request, 'subir_archivo.html')

def archivo_Desercion(request):
    if request.method == 'POST' and request.FILES['archivo_desercion']:
        archivo = request.FILES['archivo_desercion']
        df = pd.read_excel(archivo)

        # Rellenar NaN en columnas numéricas
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
        df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())

        # Definir X e y
        X = df[['Total_Matr_2015-1', 'Total_Matr_2015-2', 'Total_Matr_2016-1',
                'Total_Matr_2016-2', 'Total_Matr_2017-1', 'Total_Matr_2017-2',
                'Total_Matr_2018-1', 'Total_Matr_2018-2', 'Total_Matr_2019-1', 'Total_Matr_2019-2']]
        y = df['Indice_Deserción_2015-2']

        # División en entrenamiento y prueba
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Entrenar el modelo
        model = LinearRegression()
        model.fit(X_train, y_train)

        # Predicción y cálculo del MSE
        y_pred = model.predict(X_test)
        mse = np.mean((y_test - y_pred) ** 2)

        # Predicciones futuras (2024-2029)
        future_years = pd.DataFrame({
            'Total_Matr_2015-1': [X['Total_Matr_2015-1'].mean()] * 6,
            'Total_Matr_2015-2': [X['Total_Matr_2015-2'].mean()] * 6,
            'Total_Matr_2016-1': [X['Total_Matr_2016-1'].mean()] * 6,
            'Total_Matr_2016-2': [X['Total_Matr_2016-2'].mean()] * 6,
            'Total_Matr_2017-1': [X['Total_Matr_2017-1'].mean()] * 6,
            'Total_Matr_2017-2': [X['Total_Matr_2017-2'].mean()] * 6,
            'Total_Matr_2018-1': [X['Total_Matr_2018-1'].mean()] * 6,
            'Total_Matr_2018-2': [X['Total_Matr_2018-2'].mean()] * 6,
            'Total_Matr_2019-1': [X['Total_Matr_2019-1'].mean()] * 6,
            'Total_Matr_2019-2': [X['Total_Matr_2019-2'].mean()] * 6
        })
        future_predictions = model.predict(future_years)

        # Crear la gráfica de deserción
        plt.figure(figsize=(10,6))
        plt.plot(range(2024, 2030), future_predictions, marker='o', linestyle='-', color='b')
        plt.title('Predicción de Deserción Universitaria (2024-2029)')
        plt.xlabel('Año')
        plt.ylabel('Estudiantes Deserción')
        plt.grid(True)

        # Convertir la gráfica a una imagen en base64
        #buffer = BytesIO()
        #plt.savefig(buffer, format='png')
        #buffer.seek(0)
        #image_png = buffer.getvalue()
        #buffer.close()
        #image_base64 = base64.b64encode(image_png).decode('utf-8')
        plt.close()

        # Calcular el porcentaje de deserción
        total_matriculados = X.mean().mean()
        desercion_promedio = future_predictions.mean()
        porcentaje_desercion = (desercion_promedio / total_matriculados) * 100

        future_predictions = [round(pred, 2) for pred in future_predictions]

        # Preparar los datos para el contexto
        data = {
            'mse': mse,
            'future_predictions': future_predictions,
            'desercion_promedio': desercion_promedio,
            'total_matriculados': total_matriculados,
            'porcentaje_desercion': porcentaje_desercion,
        }

        return JsonResponse(data)

    return render(request, 'subir_archivo.html')