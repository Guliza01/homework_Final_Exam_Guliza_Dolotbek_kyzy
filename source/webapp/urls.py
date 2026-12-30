from django.urls import path
from webapp.views import (FilesListView, FilesAvailableView, FilesDetailView, FilesDownloadView,
                          FilesCreateView, FilesUpdateView, FilesDeleteView,
                          get_token_view, file_detail_by_token)

app_name = 'webapp'

urlpatterns = [
    path('', FilesListView.as_view(), name='file_list'),
    path('file/available/', FilesAvailableView.as_view(), name='file_available'),
    path('file/<int:pk>/', FilesDetailView.as_view(), name='file_view'),
    path('file/<int:pk>/download/', FilesDownloadView.as_view(), name='file_download'),
    path('file/create/', FilesCreateView.as_view(), name='file_create'),
    path('file/<int:pk>/update/', FilesUpdateView.as_view(), name='file_update'),
    path('file/<int:pk>/delete/', FilesDeleteView.as_view(), name='file_delete'),
    path('get_token/', get_token_view, name='get_token'),
    path('file/link/<uuid:token>/', file_detail_by_token, name='file_detail_by_token'),
]
