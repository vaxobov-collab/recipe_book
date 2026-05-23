from django.urls import path
from .views import recipe_list_view, recipe_create_view, recipe_detail_view, recipe_like_ajax, recipe_edit_view, recipe_delete_view
from .views import recipe_comment_ajax

urlpatterns = [
    path('recipes/', recipe_list_view, name='recipe_list'),
    path('recipes/add/', recipe_create_view, name='recipe_create'),
    path('recipes/<int:pk>/', recipe_detail_view, name='recipe_detail'), # Batafsil sahifa
    path('recipes/<int:pk>/like/', recipe_like_ajax, name='recipe_like_ajax'),# AJAX Like
    path('recipes/<int:pk>/comment/', recipe_comment_ajax, name='recipe_comment_ajax'),
    path('recipes/<int:pk>/edit/', recipe_edit_view, name='recipe_edit'),
    path('recipes/<int:pk>/delete/', recipe_delete_view, name='recipe_delete'),
]