from http import HTTPStatus
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from webapp.models import Files


User = get_user_model()

class AllowedUsersView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        file = get_object_or_404(Files, pk=pk)
        if file.author != request.user and not request.user.has_perm("webapp.change_files"):
            return Response({"error": "Недостаточно прав."}, status=HTTPStatus.FORBIDDEN)

        username = request.data.get("username")
        if not username:
            return Response({"error": "Введите имя пользователя."}, status=HTTPStatus.BAD_REQUEST)

        user = User.objects.filter(username=username).first()
        if user is None:
            return Response({"error": "Пользователь не найден."}, status=HTTPStatus.NOT_FOUND)

        if file.allowed_users.filter(pk=user.pk).exists():
            return Response({"error": "Пользователь уже добавлен."}, status=HTTPStatus.BAD_REQUEST)
        file.allowed_users.add(user)
        return Response({"id": user.pk, "username": user.username}, status=HTTPStatus.CREATED)


class AllowedUserDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk, user_id):
        file = get_object_or_404(Files, pk=pk)
        if file.author != request.user and not request.user.has_perm("webapp.change_files"):
            return Response({"error": "Недостаточно прав."}, status=HTTPStatus.FORBIDDEN)

        user = get_object_or_404(User, pk=user_id)
        file.allowed_users.remove(user)
        return Response(status=HTTPStatus.NO_CONTENT)


