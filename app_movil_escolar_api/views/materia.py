from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status, permissions
from rest_framework.response import Response

from app_movil_escolar_api.models import Materias, Maestros
from app_movil_escolar_api.serializers import MateriaSerializer


def _es_admin(user) -> bool:
    return user.is_authenticated and user.groups.filter(name="administrador").exists()

def _es_maestro(user) -> bool:
    return user.is_authenticated and user.groups.filter(name="maestro").exists()

def _es_alumno(user) -> bool:
    return user.is_authenticated and user.groups.filter(name="alumno").exists()

def _puede_ver_materias(user) -> bool:
    # Permitimos también a alumno consultar para gráficas
    return _es_admin(user) or _es_maestro(user) or _es_alumno(user)

class MateriasAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        if not _puede_ver_materias(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        materias = Materias.objects.all().order_by("id")
        serializer = MateriaSerializer(materias, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class MateriaView(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        if not _puede_ver_materias(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        materia = get_object_or_404(Materias, id=request.GET.get("id"))
        return Response(MateriaSerializer(materia).data, status=status.HTTP_200_OK)

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        if not _es_admin(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        serializer = MateriaSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @transaction.atomic
    def put(self, request, *args, **kwargs):
        if not _es_admin(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        materia = get_object_or_404(Materias, id=request.data.get("id"))
        serializer = MateriaSerializer(materia, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        if not _es_admin(request.user):
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        materia = get_object_or_404(Materias, id=request.GET.get("id"))
        materia.delete()
        return Response({"detail": "Materia eliminada"}, status=status.HTTP_200_OK)
