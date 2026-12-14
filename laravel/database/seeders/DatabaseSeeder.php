<?php

namespace Database\Seeders;

use App\Models\Parcella;
use App\Models\User;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;

class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        $dades = json_decode(file_get_contents('/demo/dades-demo.json'), true, flags: JSON_THROW_ON_ERROR);
        $usuaris = [];

        foreach ($dades['usuaris'] as $compte) {
            $usuari = User::query()->updateOrCreate(
                ['email' => $compte['email']],
                ['name' => $compte['nom'], 'password' => Hash::make($compte['password'])],
            );
            $usuaris[$compte['nom']] = $usuari;
            $usuari->tokens()->delete();
            $token = $usuari->createToken('hort-demo')->plainTextToken;
            $fitxer = '/data/token-'.$compte['nom'];
            file_put_contents($fitxer, $token);
            chmod($fitxer, 0600);
        }

        foreach ($dades['parcelles'] as $parcella) {
            Parcella::query()->updateOrCreate(
                ['id' => $parcella['id']],
                ['nom' => $parcella['nom'], 'responsable_id' => $usuaris[$parcella['responsable']]->id],
            );
        }
    }
}
