# Demo de l’API de l’hort escolar

Dos projectes locals implementen el mateix cas dels apunts del Repte 4. Una base SQLite per framework es crea amb dades de prova. Qualsevol client pot consultar les parcel·les i només la persona responsable d’una parcel·la pot crear, actualitzar o eliminar els seus regs.

[Consulta els apunts i el guió de la demostració](https://cipfpbatoi.github.io/dwes2627/04_materials/repte_04/demo_api_hort_escolar.html).

## Arrancada

Clona el repositori i entra al directori. Si ja el tens, executa `git pull` en lloc de tornar-lo a clonar.

```bash
git clone https://github.com/cipfpbatoi/api-hort-escolar.git
cd api-hort-escolar
```

Amb Docker i el complement Compose en marxa, executa la demo. Per passar la comprovació també necessites Bash i curl.

```bash
docker compose up --build --wait
bash comprova.sh
```

| | Documentació navegable | Especificació generada |
|---|---|---|
| Laravel amb Scramble | [localhost:8087/docs/api](http://127.0.0.1:8087/docs/api) | [OpenAPI Laravel](http://127.0.0.1:8087/docs/api.json) |
| Django REST framework amb drf-spectacular | [localhost:8088/api/docs/](http://127.0.0.1:8088/api/docs/) | [OpenAPI Django](http://127.0.0.1:8088/api/schema/) |

Les dues API tenen l’URL base `/api/v1` en el seu port. La parcel·la `3` és «Aromàtiques» i correspon al compte `responsable`. El compte `altre` té una credencial vàlida i és responsable de la parcel·la `7`.

## Inici i tancament de sessió

La demo prepara dos comptes locals. La contrasenya és només per a este entorn didàctic:

| Compte | Contrasenya | Parcel·la pròpia |
|---|---|---|
| `responsable@example.test` | `hort-demo-2026` | 3, Aromàtiques |
| `altre@example.test` | `hort-demo-2026` | 7, Hortalisses d’hivern |

Demana un token al mateix framework que vulgues provar:

```bash
BASE_URL=http://127.0.0.1:8087 # Laravel; usa 8088 per a Django
curl -sS "$BASE_URL/api/v1/login" \
  -H 'Accept: application/json' -H 'Content-Type: application/json' \
  -d '{"email":"responsable@example.test","password":"hort-demo-2026"}'
```

La resposta és `200` i té la forma següent:

```json
{"data":{"token":"…","token_type":"Bearer"}}
```

Envia el valor com a `Authorization: Bearer <token>`. Quan acabes, `POST /api/v1/logout` revoca el token actual i retorna `204`:

```bash
curl -sS -i -X POST "$BASE_URL/api/v1/logout" \
  -H 'Accept: application/json' -H "Authorization: Bearer $TOKEN"
```

Com a recurs auxiliar, cada servici també deixa un token inicial en els fitxers següents. És útil si vols començar directament pel CRUD sense explicar encara el login:

```bash
docker compose exec -T laravel cat /data/token-responsable
docker compose exec -T django cat /data/token-responsable
```

Per provar la denegació, canvia el nom de fitxer a `/data/token-altre`. Després d’un `logout`, el token revocat ja no és vàlid; torna a fer `login` per obtindre’n un. Posa el valor de prova en **Authorize** o envia’l com a `Authorization: Bearer <token>`. Els ports de la demo estan publicats en loopback i estes credencials són exclusivament locals.

El script inicia sessió amb els dos comptes, comprova credencials incorrectes, i valida les dues pàgines de documentació, l’OpenAPI generat i les respostes HTTP. En cada framework, una execució crea un reg de 12 litres, l’actualitza a 18 i l’elimina. Finalment tanca la sessió i comprova que el token revocat rep `401`. Després de cada operació verifica SQLite i comprova que els intents denegats o invàlids no alteren els regs. La prova funciona encara que ja hi haja regs d’una execució anterior. Executa-la amb la base de dades de demo i sense altres peticions d’escriptura en paral·lel.

Para l’entorn amb `docker compose stop` si vols conservar les dades per a la pròxima arrancada. `docker compose down` elimina els contenidors i, amb ells, les dues bases SQLite de la demo.

## On està el codi

| Peça | Laravel | Django |
|---|---|---|
| Rutes de l’API | [routes/api.php](laravel/routes/api.php) | [hort/urls_api.py](django/hort/urls_api.py) |
| Login i logout | [AuthController.php](laravel/app/Http/Controllers/AuthController.php) | [views_api.py](django/hort/views_api.py) |
| Consulta i escriptura | [HortController.php](laravel/app/Http/Controllers/HortController.php) | [views_api.py](django/hort/views_api.py) |
| Serialització | [API Resources](laravel/app/Http/Resources) | [serializers.py](django/hort/serializers.py) |
| Permís per parcel·la | [ParcellaPolicy.php](laravel/app/Policies/ParcellaPolicy.php) | [Vistes protegides](django/hort/views_api.py) |
| Dades i prova comuna | [Dades de demo](dades-demo.json) | [Script de verificació](comprova.sh) |

[Guió de cinc minuts i context de l’exemple](https://cipfpbatoi.github.io/dwes2627/04_materials/repte_04/demo_api_hort_escolar.html)
