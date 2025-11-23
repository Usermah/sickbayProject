from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard, name='dashboard'),  # Dashboard at root of the app
    # API endpoints
    path('api/beds/', views.beds_api, name='beds_api'),
    path('api/admit/', views.admit_api, name='admit_api'),
    path('api/discharge/', views.discharge_api, name='discharge_api'),
    path('api/transfer/', views.transfer_api, name='transfer_api'),
    path('api/search/', views.search_api, name='search_api'),
]
