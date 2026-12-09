from django.urls import path

from apps.public import views

app_name = 'public'

urlpatterns = [
    path('', views.home, name='home'),
    path('guides/', views.guides, name='guides'),
]
