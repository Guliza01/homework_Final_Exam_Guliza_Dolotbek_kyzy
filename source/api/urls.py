from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token
from api.views import AllowedUsersView, AllowedUserDeleteView

app_name = 'api'

urlpatterns = [
    path('files/<int:pk>/allowed-users/', AllowedUsersView.as_view(), name='allowed_users'),
    path('files/<int:pk>/allowed-users/<int:user_id>/', AllowedUserDeleteView.as_view(), name='allowed_user_delete'),
    path('login/', obtain_auth_token, name='api_token_auth'),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
]
