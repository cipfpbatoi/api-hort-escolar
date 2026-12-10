<?php

namespace Database\Seeders;

use App\Models\Parcella;
use App\Models\User;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Str;

class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        $dades = json_decode(file_get_contents('/demo/dades-demo.json'), true, flags: JSON_THROW_ON_ERROR);
        $usuaris = [];

        foreach ($dades['usuaris'] as $compte) {
            $usuari = User::query()->firstOrCreate(
                ['email' => $compte['email']],
                ['name' => $compte['nom'], 'password' => Hash::make(Str::random(32))],
            );
            $usuaris[$compte['nom']] = $usuari;
            $usuari->tokens()->where('name', 'hort-demo')->delete();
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
