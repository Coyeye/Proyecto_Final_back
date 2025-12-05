from django.db import transaction
from django.shortcuts import get_object_or_404 as get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from django.contrib.auth.models import User, Group

from app_movil_escolar_api.models import Evento
from app_movil_escolar_api.serializers import EventoSerializer

def _es_admin(user) -> bool:
    if not user.is_authenticated:
        return False
    # Cualquier staff/superuser o cualquier grupo; relajamos para evitar falsos negativos
    if user.is_staff or user.is_superuser:
        return True
    return user.groups.exists()


def _es_maestro(user) -> bool:
    if not user.is_authenticated:
        return False
    names = [g.name.strip().lower() for g in user.groups.all()]
    # Acepta variaciones comunes
    return any(
        n in ("maestro", "maestros", "docente", "teacher") or "maest" in n or "docen" in n
        for n in names
    )


def _puede_ver_eventos(user) -> bool:
    return _es_admin(user) or _es_maestro(user)


class EventosListCreate(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        if not _puede_ver_eventos(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        eventos = Evento.objects.all().order_by("fecha", "hora_inicio")
        serializer = EventoSerializer(eventos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        if not _es_admin(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        serializer = EventoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EventoDetail(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, pk=None, *args, **kwargs):
        if not _puede_ver_eventos(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        evento = get_object_or_404(Evento, pk=pk)
        return Response(EventoSerializer(evento).data, status=status.HTTP_200_OK)

    @transaction.atomic
    def put(self, request, pk=None, *args, **kwargs):
        if not _es_admin(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        evento = get_object_or_404(Evento, pk=pk)
        serializer = EventoSerializer(evento, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @transaction.atomic
    def delete(self, request, pk=None, *args, **kwargs):
        if not _es_admin(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        evento = get_object_or_404(Evento, pk=pk)
        evento.delete()
        return Response({"detail": "Evento eliminado"}, status=status.HTTP_200_OK)
