from django.db import models

# Create your models here.
class ComentarioCSV(models.Model):
    archivo = models.FileField(upload_to='archivosComentarios/')
    fecha  = models.DateTimeField(auto_now_add=True)

class archivosDesercion (models.Model):
    archivo = models.FileField(upload_to='archivos/')
    fecha  = models.DateTimeField(auto_now_add=True)