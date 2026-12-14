#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
cos=$(mktemp)
trap 'rm -f -- "$cos"' EXIT

peticio() {
    local esperat=$1 cas=$2 codi format=application/json
    shift 2
    if [[ "$cas" == "visor" ]]; then
        format=text/html
    fi
    codi=$(curl --silent --show-error --max-time 10 --output "$cos" --write-out '%{http_code}' \
        -H "Accept: $format" "$@")
    if [[ "$codi" != "$esperat" ]]; then
        printf 'S’esperava %s i s’ha rebut %s (%s)\n' "$esperat" "$codi" "$cas" >&2
        sed -n '1,12p' "$cos" >&2
        return 1
    fi
    if [[ "$cas" == "sense_cos" ]]; then
        if [[ -s "$cos" ]]; then
            printf 'La resposta 204 conté un cos inesperat.\n' >&2
            sed -n '1,12p' "$cos" >&2
            return 1
        fi
    elif [[ "$cas" != "visor" ]]; then
        docker compose exec -T django python /demo/comprova_json.py "$cas" <"$cos"
    fi
    printf '  %s  %s\n' "$codi" "$cas" >&2
}

estat_db() {
    local servei=$1 id=$2
    if [[ "$servei" == laravel ]]; then
        docker compose exec -T laravel php -r '
            $db = new PDO("sqlite:/data/hort.sqlite");
            $total = $db->query("SELECT COUNT(*) FROM regs")->fetchColumn();
            $consulta = $db->prepare("SELECT regs.parcella_id, regs.litres, users.email
                FROM regs JOIN users ON users.id = regs.usuari_id WHERE regs.id = ?");
            $consulta->execute([(int) $argv[1]]);
            $reg = $consulta->fetch(PDO::FETCH_NUM);
            echo $total, "\n";
            if ($reg) echo implode("|", $reg), "\n";
        ' -- "$id"
    else
        docker compose exec -T django python -c '
import sqlite3, sys
with sqlite3.connect("/data/hort.sqlite") as db:
    print(db.execute("SELECT COUNT(*) FROM regs").fetchone()[0])
    row = db.execute(
        "SELECT regs.parcella_id, regs.litres, auth_user.email FROM regs "
        "JOIN auth_user ON auth_user.id = regs.usuari_id WHERE regs.id = ?",
        (int(sys.argv[1]),),
    ).fetchone()
    if row:
        print("|".join(map(str, row)))
' "$id"
    fi
}

for servei in laravel django; do
    if [[ "$servei" == laravel ]]; then
        base=http://127.0.0.1:8087
        ui=/docs/api
        esquema=/docs/api.json
    else
        base=http://127.0.0.1:8088
        ui=/api/docs/
        esquema='/api/schema/?format=json'
    fi
    printf '\n%s\n' "$servei"
    URL_LOGIN="$base/api/v1/login"
    URL_LOGOUT="$base/api/v1/logout"
    URL_REG="$base/api/v1/parcelles/3/regs"

    peticio 200 visor "$base$ui"
    peticio 200 openapi "$base$esquema"
    peticio 200 cataleg "$base/api/v1/parcelles"
    login=(-H 'Content-Type: application/json')
    responsable=$(peticio 200 login "$URL_LOGIN" "${login[@]}" \
        -d '{"email":"responsable@example.test","password":"hort-demo-2026"}')
    altre=$(peticio 200 login "$URL_LOGIN" "${login[@]}" \
        -d '{"email":"altre@example.test","password":"hort-demo-2026"}')
    peticio 401 error "$URL_LOGIN" "${login[@]}" \
        -d '{"email":"responsable@example.test","password":"incorrecta"}'
    peticio 422 validacio_email "$URL_LOGIN" "${login[@]}" -d '{"password":"hort-demo-2026"}'
    abans=$(estat_db "$servei" 0)

    post=(-H 'Content-Type: application/json')
    permes=(-H "Authorization: Bearer $responsable")
    id=$(peticio 201 creat "$URL_REG" "${post[@]}" "${permes[@]}" -d '{"litres":12}')
    URL_REG_CONCRET="$URL_REG/$id"
    esperat=$(printf '%s\n3|12|responsable@example.test' "$((abans + 1))")
    [[ $(estat_db "$servei" "$id") == "$esperat" ]] || {
        printf 'El reg creat no coincidix amb la fila guardada.\n' >&2
        exit 1
    }

    peticio 401 error "$URL_REG" "${post[@]}" -d '{"litres":12}'
    peticio 401 error "$URL_REG" "${post[@]}" -H 'Authorization: Bearer token-invalid' -d '{"litres":12}'
    peticio 403 error "$URL_REG" "${post[@]}" -H "Authorization: Bearer $altre" -d '{"litres":12}'
    peticio 404 error "$base/api/v1/parcelles/999999/regs" "${post[@]}" "${permes[@]}" -d '{"litres":12}'
    peticio 422 validacio "$URL_REG" "${post[@]}" "${permes[@]}" -d '{"litres":0}'
    peticio 422 validacio "$URL_REG" "${post[@]}" "${permes[@]}" -d '{"litres":"12"}'
    if [[ "$servei" == django ]]; then
        peticio 400 error "$URL_REG" "${post[@]}" "${permes[@]}" -d '{"litres":'
        peticio 415 error "$URL_REG" -H 'Content-Type: text/plain' "${permes[@]}" -d 'litres=12'
    fi

    [[ $(estat_db "$servei" "$id") == "$esperat" ]] || {
        printf 'Una petició rebutjada ha alterat els regs.\n' >&2
        exit 1
    }

    peticio 401 error "$URL_REG_CONCRET" -X PATCH "${post[@]}" -d '{"litres":18}'
    peticio 403 error "$URL_REG_CONCRET" -X PATCH "${post[@]}" -H "Authorization: Bearer $altre" -d '{"litres":18}'
    peticio 404 error "$URL_REG/999999" -X PATCH "${post[@]}" "${permes[@]}" -d '{"litres":18}'
    peticio 422 validacio "$URL_REG_CONCRET" -X PATCH "${post[@]}" "${permes[@]}" -d '{"litres":0}'
    peticio 200 actualitzat "$URL_REG_CONCRET" -X PATCH "${post[@]}" "${permes[@]}" -d '{"litres":18}'
    esperat=$(printf '%s\n3|18|responsable@example.test' "$((abans + 1))")
    [[ $(estat_db "$servei" "$id") == "$esperat" ]] || {
        printf 'El PATCH no ha actualitzat el reg esperat.\n' >&2
        exit 1
    }

    peticio 401 error "$URL_REG_CONCRET" -X DELETE
    peticio 403 error "$URL_REG_CONCRET" -X DELETE -H "Authorization: Bearer $altre"
    peticio 404 error "$URL_REG/999999" -X DELETE "${permes[@]}"
    peticio 204 sense_cos "$URL_REG_CONCRET" -X DELETE "${permes[@]}"
    [[ $(estat_db "$servei" "$id") == "$abans" ]] || {
        printf 'El DELETE no ha eliminat només el reg esperat.\n' >&2
        exit 1
    }
    peticio 204 sense_cos "$URL_LOGOUT" -X POST "${permes[@]}"
    peticio 401 error "$URL_REG" "${post[@]}" "${permes[@]}" -d '{"litres":12}'
    printf '  SQLite: el reg %s s’ha creat, actualitzat i eliminat; els errors no han alterat les dades.\n' "$id"
done
