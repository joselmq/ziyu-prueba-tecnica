from django.urls import path
from . import views

urlpatterns = [
    path("", views.solicitar_visita, name="solicitar_visita"),
    path("empresa/", views.empresa_solicitudes, name="empresa_solicitudes"),
    path("empresa/asignar/<int:pk>/", views.asignar_jardinero, name="asignar_jardinero"),
    path("confirmar/<uuid:token>/", views.confirmar_visita, name="confirmar_visita"),
]
