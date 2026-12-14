"""Comprova la forma de les respostes HTTP de la demo."""

import json
import re
import sys
from pathlib import Path


def comprova(es_cas, cos):
    if es_cas == "cataleg":
        fixtures = json.loads(Path("/demo/dades-demo.json").read_text(encoding="utf-8"))
        esperat = [{"id": p["id"], "nom": p["nom"]} for p in fixtures["parcelles"]]
        assert cos == {"data": esperat}, cos
    elif es_cas == "creat":
        reg = cos["data"]
        assert set(reg) == {"id", "parcella_id", "litres"}, reg
        assert type(reg["id"]) is int and reg["id"] > 0, reg
        assert reg["parcella_id"] == 3 and reg["litres"] == 12, reg
        print(reg["id"])
    elif es_cas == "actualitzat":
        reg = cos["data"]
        assert set(reg) == {"id", "parcella_id", "litres"}, reg
        assert type(reg["id"]) is int and reg["id"] > 0, reg
        assert reg["parcella_id"] == 3 and reg["litres"] == 18, reg
    elif es_cas == "login":
        dades = cos["data"]
        assert set(dades) == {"token", "token_type"}, dades
        assert isinstance(dades["token"], str) and dades["token"], dades
        assert dades["token_type"] == "Bearer", dades
        print(dades["token"])
    elif es_cas == "validacio":
        errors = cos["errors"]["litres"]
        assert errors and isinstance(errors, list) and all(isinstance(e, str) for e in errors), cos
    elif es_cas == "validacio_email":
        errors = cos["errors"]["email"]
        assert errors and isinstance(errors, list) and all(isinstance(e, str) for e in errors), cos
    elif es_cas == "error":
        assert isinstance(cos.get("message", cos.get("detail")), str), cos
    elif es_cas == "openapi":
        consulta = next(v["get"] for k, v in cos["paths"].items() if k.endswith("/parcelles"))
        creacio = next(
            v["post"] for k, v in cos["paths"].items() if re.search(r"/parcelles/\{[^}]+\}/regs$", k)
        )
        gestio = next(
            v for k, v in cos["paths"].items()
            if re.search(r"/parcelles/\{[^}]+\}/regs/\{[^}]+\}$", k)
        )
        actualitzacio = gestio["patch"]
        eliminacio = gestio["delete"]
        login = next(v["post"] for k, v in cos["paths"].items() if k.endswith("/login"))
        logout = next(v["post"] for k, v in cos["paths"].items() if k.endswith("/logout"))
        assert "200" in consulta["responses"], consulta
        assert {"201", "401", "403", "404", "422"} <= creacio["responses"].keys(), creacio
        assert {"200", "401", "403", "404", "422"} <= actualitzacio["responses"].keys(), actualitzacio
        assert {"204", "401", "403", "404"} <= eliminacio["responses"].keys(), eliminacio
        assert {"200", "401", "422"} <= login["responses"].keys(), login
        assert {"204", "401"} <= logout["responses"].keys(), logout
        acces_cataleg = consulta.get("security", cos.get("security", []))
        assert not acces_cataleg or {} in acces_cataleg, consulta
        acces_login = login.get("security", cos.get("security", []))
        assert not acces_login or {} in acces_login, login
        seguretat = creacio.get("security", cos.get("security", []))
        assert seguretat and {} not in seguretat, creacio
        esquemes = cos["components"]["securitySchemes"]
        assert any(
            esquemes[nom].get("scheme", "").lower() == "bearer"
            for requisit in seguretat for nom in requisit
        ), seguretat
        esquema = creacio["requestBody"]["content"]["application/json"]["schema"]
        if "$ref" in esquema:
            esquema = cos["components"]["schemas"][esquema["$ref"].rsplit("/", 1)[-1]]
        assert "litres" in esquema["required"], esquema
        for operacio in (actualitzacio, eliminacio, logout):
            seguretat = operacio.get("security", cos.get("security", []))
            assert seguretat and {} not in seguretat, operacio
        esquema = actualitzacio["requestBody"]["content"]["application/json"]["schema"]
        if "$ref" in esquema:
            esquema = cos["components"]["schemas"][esquema["$ref"].rsplit("/", 1)[-1]]
        assert "litres" in esquema["required"], esquema
        esquema = login["requestBody"]["content"]["application/json"]["schema"]
        if "$ref" in esquema:
            esquema = cos["components"]["schemas"][esquema["$ref"].rsplit("/", 1)[-1]]
        assert {"email", "password"} <= set(esquema["required"]), esquema
    else:
        raise ValueError(f"Cas desconegut: {es_cas}")


comprova(sys.argv[1], json.load(sys.stdin))
