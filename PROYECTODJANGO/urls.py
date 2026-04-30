from django.urls import path
from . import controller

urlpatterns = [
    path('', controller.home, name='home'),
    path('ordenar/', controller.index, name='index'),
    path('api/process_order/', controller.process_order, name='process_order'),
]