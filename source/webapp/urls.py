from django.urls import path
from webapp.views import FilesListView, FilesDetailView, FilesCreateView, FilesUpdateView, FilesDeleteView

app_name = 'webapp'

urlpatterns = [
    path('', FilesListView.as_view(), name='file_list'),
    path('file/<int:pk>/', FilesDetailView.as_view(), name='file_view'),
    path('file/create/', FilesCreateView.as_view(), name='file_create'),
    path('file/<int:pk>/update/', FilesUpdateView.as_view(), name='file_update'),
    path('file/<int:pk>/delete/', FilesDeleteView.as_view(), name='file_delete'),
]