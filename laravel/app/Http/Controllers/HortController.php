<?php

namespace App\Http\Controllers;

use App\Http\Resources\ParcellaResource;
use App\Http\Resources\RegResource;
use App\Models\Parcella;
use App\Models\Reg;
use Dedoc\Scramble\Attributes\Response;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Http\Resources\Json\AnonymousResourceCollection;
use Illuminate\Http\Response as HttpResponse;
use Illuminate\Support\Facades\Gate;

class HortController
{
    /** Consulta el catàleg públic de parcel·les. */
    #[Response(200, 'Parcel·les ordenades per identificador.', type: 'array{data: list<array{id: int, nom: string}>}')]
    public function index(): AnonymousResourceCollection
    {
        $parcelles = Parcella::query()
            ->orderBy('id')
            ->get();

        return ParcellaResource::collection($parcelles);
    }

    #[Response(200, 'Parcel·les ordenades per identificador.', type: 'array{data: list<array{id: int, nom: string}>}')]
    public function show(Parcella $parcella): ParcellaResource
    {
        return new ParcellaResource($parcella);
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
        Gate::authorize('gestionarRegs', $parcella);

        $dades = $request->validate([
            'litres' => ['bail', 'required', 'integer:strict', 'between:1,100'],
        ]);

        $reg = new Reg();
        $reg->parcella_id = $parcella->id;
        $reg->usuari_id = $request->user()->id;
        $reg->litres = $dades['litres'];
        $reg->save();

        return (new RegResource($reg))
            ->response()
            ->setStatusCode(201);
    }

    /** Actualitza parcialment un reg d'una parcel·la. */
    #[Response(200, 'Reg actualitzat.', type: 'array{data: array{id: int, parcella_id: int, litres: int}}')]
    #[Response(401, 'Falta una credencial vàlida.', type: 'array{message: string}')]
    #[Response(403, 'La persona autenticada no té permís.', type: 'array{message: string}')]
    #[Response(404, 'La parcel·la o el reg no existix.', type: 'array{message: string}')]
    #[Response(422, 'Les dades no passen la validació.', type: 'array{message: string, errors: array{litres: list<string>}}')]
    public function update(Request $request, int $parcellaId, int $regId): RegResource
    {
        $parcella = Parcella::query()->findOrFail($parcellaId);
        Gate::authorize('gestionarRegs', $parcella);
        $reg = $this->trobaReg($parcella, $regId);

        $dades = $request->validate([
            'litres' => ['bail', 'required', 'integer:strict', 'between:1,100'],
        ]);

        $reg->litres = $dades['litres'];
        $reg->save();

        return new RegResource($reg);
    }

    /** Elimina un reg d'una parcel·la. */
    #[Response(204, 'Reg eliminat.')]
    #[Response(401, 'Falta una credencial vàlida.', type: 'array{message: string}')]
    #[Response(403, 'La persona autenticada no té permís.', type: 'array{message: string}')]
    #[Response(404, 'La parcel·la o el reg no existix.', type: 'array{message: string}')]
    public function destroy(int $parcellaId, int $regId): HttpResponse
    {
        $parcella = Parcella::query()->findOrFail($parcellaId);
        Gate::authorize('gestionarRegs', $parcella);
        $reg = $this->trobaReg($parcella, $regId);

        $reg->delete();

        return response()->noContent();
    }

    private function trobaReg(Parcella $parcella, int $regId): Reg
    {
        return Reg::query()
            ->where('parcella_id', $parcella->id)
            ->findOrFail($regId);
    }
}
