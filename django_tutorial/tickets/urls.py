
from django.urls import path

from .views import (
    ticket_list_create,
    ticket_detail,
    category_list,
    ticket_comments,
)

urlpatterns = [
    path('', ticket_list_create, name='ticket-list'),
    path('<int:pk>/', ticket_detail, name='ticket-detail'),
    path('<int:pk>/comments/', ticket_comments, name='ticket-comments'),
    path('categories/', category_list, name='category-list'),
]

