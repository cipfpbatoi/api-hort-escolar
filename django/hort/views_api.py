from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.decorators import (
    api_view, authentication_classes, parser_classes, permission_classes, renderer_classes,
)
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response

from .models import Parcella, Reg
from .serializers import (
    CatalegRespostaSerializer,
    ErrorHTTPSerializer,
    ErrorValidacioSerializer,
    LoginEntradaSerializer,
    LoginRespostaSerializer,
    ParcellaSerializer,
    RegEntradaSerializer,
    RegPublicSerializer,
    RegRespostaSerializer,
)


class BearerAuthentication(TokenAuthentication):
    keyword = "Bearer"


@extend_schema(
    operation_id="iniciaSessio",
    summary="Inicia sessió i retorna un token Bearer",
    request=LoginEntradaSerializer,
    responses={
        200: LoginRespostaSerializer,
        400: ErrorHTTPSerializer,
        401: ErrorHTTPSerializer,
        415: ErrorHTTPSerializer,
        422: ErrorValidacioSerializer,
    },
)
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
@parser_classes([JSONParser])
@renderer_classes([JSONRenderer])
def login(request):
    entrada = LoginEntradaSerializer(data=request.data)
    if not entrada.is_valid():
        return Response({"errors": entrada.errors}, status=422)

    usuari = get_user_model().objects.filter(email=entrada.validated_data["email"]).first()
    if usuari is None or not usuari.check_password(entrada.validated_data["password"]):
        return Response({"detail": "Credencials incorrectes."}, status=401)

    token, _ = Token.objects.get_or_create(user=usuari)
    return Response({"data": {"token": token.key, "token_type": "Bearer"}})


@extend_schema(
    operation_id="tancaSessio",
    summary="Revoca el token Bearer actual",
    request=None,
    responses={204: None, 401: ErrorHTTPSerializer},
)
@api_view(["POST"])
@authentication_classes([BearerAuthentication])
@permission_classes([IsAuthenticated])
@renderer_classes([JSONRenderer])
def logout(request):
    request.auth.delete()
    return Response(status=204)


@extend_schema(
    operation_id="llistaParcelles",
    summary="Consulta el catàleg públic de parcel·les",
    responses={200: CatalegRespostaSerializer},
)
@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
@renderer_classes([JSONRenderer])
def cataleg(request):
    parcelles = Parcella.objects.order_by("id")
    return Response({"data": ParcellaSerializer(parcelles, many=True).data})


@extend_schema(
    operation_id="registraReg",
    summary="Registra un reg en una parcel·la",
    description="La persona autenticada ha de ser la responsable de la parcel·la.",
    request=RegEntradaSerializer,
    responses={
        201: RegRespostaSerializer,
        400: ErrorHTTPSerializer,
        401: ErrorHTTPSerializer,
        403: ErrorHTTPSerializer,
        404: ErrorHTTPSerializer,
        415: ErrorHTTPSerializer,
        422: ErrorValidacioSerializer,
    },
)
@api_view(["POST"])
@authentication_classes([BearerAuthentication])
@permission_classes([IsAuthenticated])
@parser_classes([JSONParser])
@renderer_classes([JSONRenderer])
def registrar_reg(request, parcella_id):
    parcella = get_object_or_404(Parcella, pk=parcella_id)
    if parcella.responsable_id != request.user.pk:
        raise PermissionDenied("Només la persona responsable pot registrar un reg.")

    entrada = RegEntradaSerializer(data=request.data)
    if not entrada.is_valid():
        return Response({"errors": entrada.errors}, status=422)

    reg = Reg.objects.create(
        parcella=parcella, usuari=request.user, litres=entrada.validated_data["litres"]
    )
    return Response(
        {"data": RegPublicSerializer(reg).data},
        status=201,
    )


@extend_schema(
    methods=["PATCH"],
    operation_id="actualitzaReg",
    summary="Actualitza parcialment un reg d'una parcel·la",
    description="La persona autenticada ha de ser la responsable de la parcel·la.",
    request=RegEntradaSerializer,
    responses={
        200: RegRespostaSerializer,
        400: ErrorHTTPSerializer,
        401: ErrorHTTPSerializer,
        403: ErrorHTTPSerializer,
        404: ErrorHTTPSerializer,
        415: ErrorHTTPSerializer,
        422: ErrorValidacioSerializer,
    },
)
@extend_schema(
    methods=["DELETE"],
    operation_id="eliminaReg",
    summary="Elimina un reg d'una parcel·la",
    description="La persona autenticada ha de ser la responsable de la parcel·la.",
    request=None,
    responses={
        204: None,
        401: ErrorHTTPSerializer,
        403: ErrorHTTPSerializer,
        404: ErrorHTTPSerializer,
    },
)
@api_view(["PATCH", "DELETE"])
@authentication_classes([BearerAuthentication])
@permission_classes([IsAuthenticated])
@parser_classes([JSONParser])
@renderer_classes([JSONRenderer])
def gestionar_reg(request, parcella_id, reg_id):
    parcella = get_object_or_404(Parcella, pk=parcella_id)
    if parcella.responsable_id != request.user.pk:
        raise PermissionDenied("Només la persona responsable pot gestionar els regs.")

    reg = get_object_or_404(Reg, pk=reg_id, parcella=parcella)
    if request.method == "PATCH":
        entrada = RegEntradaSerializer(data=request.data)
        if not entrada.is_valid():
            return Response({"errors": entrada.errors}, status=422)

        reg.litres = entrada.validated_data["litres"]
        reg.save(update_fields=["litres"])
        return Response({"data": RegPublicSerializer(reg).data})

    reg.delete()
    return Response(status=204)
