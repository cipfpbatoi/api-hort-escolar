<?php

use App\Http\Controllers\AuthController;
use App\Http\Controllers\HortController;
use Illuminate\Support\Facades\Route;

Route::prefix('v1')->group(function (): void {
    Route::post('/login', [AuthController::class, 'login'])->name('auth.login');
    Route::post('/logout', [AuthController::class, 'logout'])
        ->middleware('auth:sanctum')
        ->name('auth.logout');
    Route::get('/parcelles', [HortController::class, 'index'])->name('parcelles.index');
    Route::get('/parcelles/{parcella}', [HortController::class, 'show'])
        ->whereNumber('id')
        ->name('parcelles.show');
    Route::post('/parcelles/{id}/regs', [HortController::class, 'store'])
        ->whereNumber('id')
        ->middleware('auth:sanctum')
        ->name('regs.store');
    Route::patch('/parcelles/{parcellaId}/regs/{regId}', [HortController::class, 'update'])
        ->whereNumber('parcellaId')
        ->whereNumber('regId')
        ->middleware('auth:sanctum')
        ->name('regs.update');
    Route::delete('/parcelles/{parcellaId}/regs/{regId}', [HortController::class, 'destroy'])
        ->whereNumber('parcellaId')
        ->whereNumber('regId')
        ->middleware('auth:sanctum')
        ->name('regs.destroy');
});
