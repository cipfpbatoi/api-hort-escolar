<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('users', function (Blueprint $table): void {
            $table->id();
            $table->string('name');
            $table->string('email')->unique();
            $table->string('password');
            $table->timestamps();
        });

        Schema::create('parcelles', function (Blueprint $table): void {
            $table->id();
            $table->string('nom');
            $table->foreignId('responsable_id')->constrained('users')->restrictOnDelete();
            $table->timestamps();
        });

        Schema::create('regs', function (Blueprint $table): void {
            $table->id();
            $table->foreignId('parcella_id')->constrained('parcelles')->restrictOnDelete();
            $table->foreignId('usuari_id')->constrained('users')->restrictOnDelete();
            $table->unsignedSmallInteger('litres');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('regs');
        Schema::dropIfExists('parcelles');
        Schema::dropIfExists('users');
    }
};
