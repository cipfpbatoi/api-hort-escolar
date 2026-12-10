<?php

namespace App\Http\Controllers;

use App\Models\Parcella;
use App\Models\Reg;
use Dedoc\Scramble\Attributes\Response;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Gate;

class HortController
{
    /** Consulta el catàleg públic de parcel·les. */
    #[Response(200, 'Parcel·les ordenades per identificador.', type: 'array{data: list<array{id: int, nom: string}>}')]
    public function index(): JsonResponse
    {
        $parcelles = Parcella::query()
            ->orderBy('id')
            ->get(['id', 'nom'])
            ->map(fn (Parcella $parcella): array => [
                'id' => $parcella->id,
                'nom' => $parcella->nom,
            ]);

        return response()->json(['data' => $parcelles]);
    }

    /**
     * Registra un reg en una parcel·la.
     *
     * La persona autenticada ha de ser la responsable de la parcel·la.
     */
    #[Response(201, 'Reg creat.', type: 'array{data: array{id: int, parcella_id: int, litres: int}}')]
    #[Response(401, 'Falta una credencial vàlida.', type: 'array{message: string}')]
    #[Response(403, 'La persona autenticada no té permís.', type: 'array{message: string}')]
    #[Response(404, 'La parcel·la no existix.', type: 'array{message: string}')]
    #[Response(422, 'Les dades no passen la validació.', type: 'array{message: string, errors: array{litres: list<string>}}')]
    public function store(Request $request, int $id): JsonResponse
    {
        $parcella = Parcella::query()->findOrFail($id);
        Gate::authorize('registrarReg', $parcella);

        $dades = $request->validate([
            'litres' => ['bail', 'required', 'integer:strict', 'between:1,100'],
        ]);

        $reg = new Reg();
        $reg->parcella_id = $parcella->id;
        $reg->usuari_id = $request->user()->id;
        $reg->litres = $dades['litres'];
        $reg->save();

        return response()->json([
            'data' => ['id' => $reg->id, 'parcella_id' => $reg->parcella_id, 'litres' => $reg->litres],
        ], 201);
    }
}
