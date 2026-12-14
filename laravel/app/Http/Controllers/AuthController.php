<?php

namespace App\Http\Controllers;

use App\Models\User;
use Dedoc\Scramble\Attributes\Response;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Http\Response as HttpResponse;
use Illuminate\Support\Facades\Hash;

class AuthController
{
    /** Inicia sessió i retorna un token Bearer. */
    #[Response(200, 'Credencial vàlida.', type: 'array{data: array{token: string, token_type: string}}')]
    #[Response(401, 'Credencials incorrectes.', type: 'array{message: string}')]
    #[Response(422, 'Les dades no passen la validació.', type: 'array{message: string, errors: array<string, list<string>>}')]
    public function login(Request $request): JsonResponse
    {
        $dades = $request->validate([
            'email' => ['bail', 'required', 'email'],
            'password' => ['bail', 'required', 'string'],
        ]);

        $usuari = User::query()->where('email', $dades['email'])->first();
        if (!$usuari || !Hash::check($dades['password'], $usuari->password)) {
            return response()->json(['message' => 'Credencials incorrectes.'], 401);
        }

        $usuari->tokens()->where('name', 'hort-login')->delete();
        $token = $usuari->createToken('hort-login')->plainTextToken;

        return response()->json([
            'data' => ['token' => $token, 'token_type' => 'Bearer'],
        ]);
    }

    /** Revoca el token Bearer de la petició actual. */
    #[Response(204, 'Token revocat.')]
    #[Response(401, 'Falta una credencial vàlida.', type: 'array{message: string}')]
    public function logout(Request $request): HttpResponse
    {
        $request->user()->currentAccessToken()->delete();

        return response()->noContent();
    }
}
