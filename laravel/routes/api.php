<?php

use App\Http\Controllers\HortController;
use Illuminate\Support\Facades\Route;

Route::prefix('v1')->group(function (): void {
    Route::get('/parcelles', [HortController::class, 'index'])->name('parcelles.index');
    Route::post('/parcelles/{id}/regs', [HortController::class, 'store'])
        ->whereNumber('id')
        ->middleware('auth:sanctum')
        ->name('regs.store');
});
