from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'gestion'

urlpatterns = [
    path('connexion/', auth_views.LoginView.as_view(
        template_name='gestion/login.html',
        redirect_authenticated_user=True,
    ), name='login'),
    path('deconnexion/', auth_views.LogoutView.as_view(), name='logout'),
    path('', views.accueil, name='accueil'),
    path('all_apprenant/', views.get_apprenant, name='app'),
    path('add_app/', views.add_apprenant, name='add_app'),
    path('add_forma/', views.add_formation, name='add_forma'),
    path('all_forma/', views.get_formation, name='forma'),
    path('formation/<int:id>/', views.detail_formation, name='formation_detail'),
    path('formation/<int:id>/modifier/', views.update_forma, name='update_forma'),
    path('add/', views.inscription, name='add'),
    path('apprenant/<int:id>/', views.detail, name='detail'),

    # la partie update et delete
    path("inscription/<int:id>/modifier/", views.update_insc, name= 'update_insc'),
    path("inscription/<int:id>/supprimer/", views.delete_inscription, name= 'delete_insc'),
    path("inscriptions/supprimees/", views.inscriptions_supprimees, name='inscriptions_supprimees'),
    path("inscription/<int:id>/restaurer/", views.restore_inscription, name='restore_inscription'),
    path("apprenant/<int:id>/supprimer/", views.delete_app, name= 'delete_app'),
    path("apprenant/<int:id>/modifier/", views.update_app, name= 'update_app'),
    path("list_apprenant", views.apprenant, name= 'list'),
]