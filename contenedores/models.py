from django.db import models

#Modelo del contenedor. 

class Contenedor(models.Model): 
    id = models.AutoField(primary_key=True)
    codigo = models.CharField(max_length=50, unique=True)
    descripcion = models.TextField()
    paso_actual = models.IntegerField(default= 1)
    fecha_creacion = models.DateField()
    actualizado = models.DateField(null=True, blank=True)
    estado = models.CharField(max_length=50)
    
    def __str__(self):
        return f" ID: {self.id} - Contenedor: {self.codigo} - Descripcion: {self.descripcion} - Paso_Actual: {self.paso_actual} - Fecha: {self.fecha_creacion}"
