from django.urls import path
from . import views

urlpatterns = [
    path('land', views.landing_page, name='landing_page'),
    
    path('call/', views.video_call, name='video_call'),
]
