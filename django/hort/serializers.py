from rest_framework import serializers

from .models import Parcella


class ParcellaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parcella
        fields = ("id", "nom")


class CatalegRespostaSerializer(serializers.Serializer):
    data = ParcellaSerializer(many=True)


class LoginEntradaSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class TokenPublicSerializer(serializers.Serializer):
    token = serializers.CharField()
    token_type = serializers.CharField()


class LoginRespostaSerializer(serializers.Serializer):
    data = TokenPublicSerializer()


class EnterJSON(serializers.IntegerField):
    def to_internal_value(self, data):
        if type(data) is not int:
            self.fail("invalid")
        return super().to_internal_value(data)


class RegEntradaSerializer(serializers.Serializer):
    litres = EnterJSON(min_value=1, max_value=100)


class RegPublicSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    parcella_id = serializers.IntegerField()
    litres = serializers.IntegerField()


class RegRespostaSerializer(serializers.Serializer):
    data = RegPublicSerializer()


class ErrorHTTPSerializer(serializers.Serializer):
    detail = serializers.CharField()


class ErrorValidacioSerializer(serializers.Serializer):
    errors = serializers.DictField(child=serializers.ListField(child=serializers.CharField()))
