from django.urls import path
from . import views

urlpatterns = [
    #path('contenedor/<int:id>/', views.detalle_contenedor, name='detalle_contenedor'),
    path('registrar', views.registrar_contenedor, name='registrar_contenedor'),
    path('dash/', views.view_dash, name='dash'), 
    path('buscar/', views.detalle_contenedor, name='buscar_contenedor'),
    path('actualizar/', views.actualizar_contenedor, name='actualizar_contenedor'),
    path('eliminar/', views.eliminar_contenedor, name='eliminar_contenedor'),
    path('pdf/', views.pdf_contenedor, name='pdf_contenedor'),
    path('pdfGeneral/', views.pdf_general, name='pdf_general'),
]