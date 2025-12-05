from django.contrib.auth.models import User
from rest_framework import serializers
from app_movil_escolar_api.models import *
from .models import Evento

class UserSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    email = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = ('id','first_name','last_name', 'email')

class AdminSerializer(serializers.ModelSerializer):
    user=UserSerializer(read_only=True)
    class Meta:
        model = Administradores
        fields = '__all__'

class AlumnoSerializer(serializers.ModelSerializer):
    user=UserSerializer(read_only=True)
    class Meta:
        model = Alumnos
        fields = '__all__'

class MaestroSerializer(serializers.ModelSerializer):
    user=UserSerializer(read_only=True)
    class Meta:
        model = Maestros
        fields = '__all__'


class MateriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Materias
        fields = "__all__"

    def validate_nrc(self, value):
        if len(value) != 6 or not value.isdigit():
            raise serializers.ValidationError("El NRC debe ser numérico de 6 dígitos.")
        return value

    def validate_seccion(self, value):
        if len(value) != 3 or not value.isdigit():
            raise serializers.ValidationError("La sección debe ser numérica de 3 dígitos.")
        return value

    def validate_salon(self, value):
        if len(value) > 15:
            raise serializers.ValidationError("El salón no puede exceder 15 caracteres.")
        if not all(ch.isalnum() or ch.isspace() for ch in value):
            raise serializers.ValidationError("El salón solo permite caracteres alfanuméricos y espacios.")
        return value

    def validate_creditos(self, value):
        if value <= 0 or value > 99:
            raise serializers.ValidationError("Los créditos deben ser un entero positivo de máximo 2 dígitos.")
        return value

    def validate(self, attrs):
        inicio = attrs.get("hora_inicio")
        fin = attrs.get("hora_fin")
        dias = attrs.get("dias") or []

        if not dias:
            raise serializers.ValidationError({"dias": "Seleccione al menos un día."})

        # Validar que las etiquetas de días sean strings simples
        valid_days = {"Lunes", "Martes", "Miercoles", "Miércoles", "Jueves", "Viernes"}
        if not all(isinstance(d, str) and d.strip() in valid_days for d in dias):
            raise serializers.ValidationError({"dias": "Días inválidos."})

        if inicio and fin and inicio >= fin:
            raise serializers.ValidationError({"hora_fin": "La hora de fin debe ser mayor a la hora de inicio."})

        nombre = attrs.get("nombre", "")
        if not all(ch.isalpha() or ch.isspace() for ch in nombre):
            raise serializers.ValidationError({"nombre": "El nombre solo permite letras y espacios."})

        return attrs

class EventoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evento
        fields = '__all__'

    def validate(self, data):
        hi = data.get('hora_inicio')
        hf = data.get('hora_fin')
        if hi and hf and hi >= hf:
            raise serializers.ValidationError("hora_fin debe ser mayor que hora_inicio")
        return data