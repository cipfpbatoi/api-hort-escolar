<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Parcella extends Model
{
    protected $table = 'parcelles';

    protected $fillable = ['id', 'nom', 'responsable_id'];
}
