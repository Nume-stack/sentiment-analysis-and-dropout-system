from django.urls import path
from . import views

urlpatterns = [
    path('subir_archivo/', views.subir_archivo, name='subir_archivo'),
    path('archivo_desercion/', views.archivo_Desercion, name='archivo_desercion'),  # Nueva ruta para archivo_Desercion
]