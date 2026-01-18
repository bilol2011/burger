from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('book-table/', views.book_table, name='book_table'),
    path('set-language/<str:lang>/', views.set_language, name='set_language'),
]
