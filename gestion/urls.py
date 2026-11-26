from django.urls import path
from . import views

app_name = 'gestion'

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('all_apprenant/', views.get_apprenant, name='app'),
    path('add_app/', views.add_apprenant, name='add_app'),
    path('add_forma/', views.add_formation, name='add_forma'),
    path('all_forma/', views.get_formation, name='forma'),
    path('add/', views.inscription, name='add'),
    path('apprenant/<int:id>/', views.detail, name='detail'),

    # la partie update et delete
    path("inscription/<int:id>/modifier/", views.update_insc, name= 'update_insc'),
    path("inscription/<int:id>/supprimer/", views.delete_inscription, name= 'delete_insc'),
    path("apprenant/<int:id>/supprimer/", views.delete_app, name= 'delete_app'),
    path("apprenant/<int:id>/modifier/", views.update_app, name= 'update_app'),
    path("list_apprenant", views.apprenant, name= 'list'),
]