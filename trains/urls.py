from django.urls import path
from . import views

app_name = 'trains'

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search_trains, name='search'),
    path('train/<int:train_id>/', views.train_detail, name='train_detail'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
]
