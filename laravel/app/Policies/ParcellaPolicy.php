<?php

namespace App\Policies;

use App\Models\Parcella;
use App\Models\User;

class ParcellaPolicy
{
    public function registrarReg(User $user, Parcella $parcella): bool
    {
        return $parcella->responsable_id === $user->id;
    }
}
