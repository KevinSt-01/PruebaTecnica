from django.contrib import admin
from .models import Contenedor

admin.site.register(Contenedor)


class ContenedorAdmin(admin.ModelAdmin):
    list_display = ('id','codigo', 'descripcion', 'paso_actual','fecha_creacion', 'actualizado')
    readonly_fields = ('paso_actual',)
    
