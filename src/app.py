from __future__ import annotations

from datetime import date
from typing import Any

from flask import Flask, Response, abort, redirect, render_template, request, url_for

from src.db import init_app as init_db_app, obtenir_connexio
from src.moviments import (
    actualitzar_moviment,
    crear_moviment,
    eliminar_moviment,
    exportar_moviments_csv,
    llistar_moviments,
    obtenir_moviment_per_id,
)
from src.objectius import (
    actualitzar_objectiu,
    crear_aportacio,
    crear_objectiu,
    eliminar_aportacio,
    eliminar_objectiu,
    llistar_aportacions,
    llistar_objectius,
    obtenir_aportacio_per_id,
    obtenir_objectiu_per_id,
)
from src.pressupostos import (
    calcular_estat_pressupost,
    desar_pressupost,
    obtenir_pressupost,
)
from src.resum import (
    calcular_despeses_per_categoria,
    calcular_resum,
    calcular_resum_mensual,
    formatar_import_centims,
)
from src.validacio import ErrorValidacio, validar_filtres, validar_mes_filtre


def create_app(test_config: dict | None = None) -> Flask:
    """Crea i configura l'aplicació Flask de StudyBudget."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
    )

    if test_config:
        app.config.update(test_config)

    init_db_app(app)

    def _render_pagina_principal(
        connexio,
        filtres_enviats: dict[str, str],
        filtres: dict[str, Any] | None = None,
        errors: dict[str, str] | None = None,
        status: int = 200,
    ):
        categories_per_tipus = _obtenir_categories_per_tipus(connexio)
        categories = categories_per_tipus["DESPESA"] + categories_per_tipus["INGRES"]
        categoria_enviada = filtres_enviats.get("categoria_id", "")
        if categoria_enviada and categoria_enviada not in {
            str(categoria["id"]) for categoria in categories
        }:
            categories.append({"id": categoria_enviada, "nom": categoria_enviada, "tipus": ""})
        mesos = _obtenir_mesos(connexio)
        mes_enviat = filtres_enviats.get("mes", "")
        if mes_enviat and mes_enviat not in mesos:
            mesos.append(mes_enviat)
            mesos.sort()
        resum = calcular_resum(connexio)
        return (
            render_template(
                "index.html",
                moviments=llistar_moviments(connexio, filtres),
                categories=categories,
                categories_per_tipus=categories_per_tipus,
                mesos=mesos,
                filtres=filtres_enviats,
                errors=errors or {},
                total_ingressos=formatar_import_centims(resum["total_ingressos_centims"]),
                total_despeses=formatar_import_centims(resum["total_despeses_centims"]),
                saldo=formatar_import_centims(resum["saldo_centims"]),
                formatar_import_centims=formatar_import_centims,
                missatge_confirmacio=request.args.get("missatge"),
            ),
            status,
        )

    @app.get("/")
    def pagina_principal():
        connexio = obtenir_connexio()
        filtres_enviats = {
            "mes": request.args.get("mes", ""),
            "tipus": request.args.get("tipus", ""),
            "categoria_id": request.args.get("categoria_id", ""),
        }
        try:
            filtres = validar_filtres(filtres_enviats, connexio)
        except ErrorValidacio as exc:
            return _render_pagina_principal(
                connexio, filtres_enviats, errors=exc.errors, status=400
            )

        categoria_seleccionada = ""
        if filtres["categoria_id"] is not None:
            categoria_seleccionada = str(filtres["categoria_id"])
        filtres_enviats = {
            "mes": filtres["mes"] or "",
            "tipus": filtres["tipus"] or "",
            "categoria_id": categoria_seleccionada,
        }
        return _render_pagina_principal(connexio, filtres_enviats, filtres)

    @app.get("/moviments/exportar")
    def exportar_moviments():
        connexio = obtenir_connexio()
        filtres_enviats = {
            "mes": request.args.get("mes", ""),
            "tipus": request.args.get("tipus", ""),
            "categoria_id": request.args.get("categoria_id", ""),
        }
        try:
            filtres = validar_filtres(filtres_enviats, connexio)
        except ErrorValidacio as exc:
            return _render_pagina_principal(
                connexio, filtres_enviats, errors=exc.errors, status=400
            )
        categoria_seleccionada = ""
        if filtres["categoria_id"] is not None:
            categoria_seleccionada = str(filtres["categoria_id"])
        filtres_enviats = {
            "mes": filtres["mes"] or "",
            "tipus": filtres["tipus"] or "",
            "categoria_id": categoria_seleccionada,
        }
        csv_text = exportar_moviments_csv(connexio, filtres)
        resposta = Response(csv_text, mimetype="text/csv; charset=utf-8")
        resposta.headers["Content-Disposition"] = 'attachment; filename="moviments.csv"'
        return resposta

    def _obtenir_mesos(connexio) -> list[str]:
        return sorted({moviment["data"][:7] for moviment in llistar_moviments(connexio)})

    def _render_resum_mensual(
        connexio,
        mes: str,
        errors: dict[str, str] | None = None,
        status: int = 200,
    ):
        mesos = _obtenir_mesos(connexio)
        if mes and mes not in mesos:
            mesos.append(mes)
            mesos.sort()
        if errors:
            resum = {
                "total_ingressos_centims": 0,
                "total_despeses_centims": 0,
                "saldo_centims": 0,
            }
            despeses: list[dict[str, Any]] = []
        else:
            resum = calcular_resum_mensual(mes, connexio)
            despeses = calcular_despeses_per_categoria(mes, connexio)
        estat_pressupost = calcular_estat_pressupost(mes, connexio)
        return (
            render_template(
                "resum.html",
                mes=mes,
                mesos=mesos,
                errors=errors or {},
                total_ingressos=formatar_import_centims(resum["total_ingressos_centims"]),
                total_despeses=formatar_import_centims(resum["total_despeses_centims"]),
                saldo=formatar_import_centims(resum["saldo_centims"]),
                despeses_per_categoria=despeses,
                estat_pressupost=estat_pressupost,
                formatar_import_centims=formatar_import_centims,
                missatge_confirmacio=request.args.get("missatge"),
            ),
            status,
        )

    @app.get("/resum")
    def resum_mensual():
        connexio = obtenir_connexio()
        mes_enviat = request.args.get("mes", "").strip()
        if not mes_enviat:
            return _render_resum_mensual(connexio, date.today().strftime("%Y-%m"))
        try:
            mes = validar_mes_filtre(mes_enviat)
        except ErrorValidacio as exc:
            return _render_resum_mensual(connexio, mes_enviat, exc.errors, 400)
        return _render_resum_mensual(connexio, mes)

    def _render_formulari_pressupost(
        mes: str,
        valors: dict[str, str],
        errors: dict[str, str] | None = None,
        status: int = 200,
    ):
        connexio = obtenir_connexio()
        pressupost = obtenir_pressupost(mes, connexio) if mes else None
        limit_formatejat = (
            formatar_import_centims(pressupost["limit_centims"]) if pressupost else ""
        )
        return (
            render_template(
                "pressupost.html",
                mes=mes,
                valors=valors,
                errors=errors or {},
                limit_formatejat=limit_formatejat,
            ),
            status,
        )

    @app.get("/pressupost")
    def formulari_pressupost():
        connexio = obtenir_connexio()
        mes_enviat = request.args.get("mes", "").strip()
        if not mes_enviat:
            mes = date.today().strftime("%Y-%m")
        else:
            try:
                mes = validar_mes_filtre(mes_enviat)
            except ErrorValidacio as exc:
                return _render_formulari_pressupost(
                    mes_enviat, {"mes": mes_enviat, "limit": ""}, exc.errors, 400
                )
        pressupost = obtenir_pressupost(mes, connexio)
        limit = ""
        if pressupost is not None:
            limit = (
                formatar_import_centims(pressupost["limit_centims"])
                .replace(" €", "")
                .replace(",", ".")
            )
        return _render_formulari_pressupost(mes, {"mes": mes, "limit": limit}, {})

    @app.post("/pressupost")
    def desar_pressupost_ruta():
        connexio = obtenir_connexio()
        valors = {
            "mes": request.form.get("mes", "").strip(),
            "limit": request.form.get("limit", "").strip(),
        }
        try:
            desar_pressupost(valors, connexio)
        except ErrorValidacio as exc:
            mes = valors["mes"] or date.today().strftime("%Y-%m")
            return _render_formulari_pressupost(mes, valors, exc.errors, 400)
        return redirect(
            url_for(
                "resum_mensual",
                mes=valors["mes"],
                missatge="Pressupost desat correctament.",
            ),
            code=303,
        )

    @app.get("/objectius")
    def llista_objectius():
        connexio = obtenir_connexio()
        return render_template(
            "objectius.html",
            objectius=llistar_objectius(connexio),
            formatar_import_centims=formatar_import_centims,
            missatge_confirmacio=request.args.get("missatge"),
        )

    @app.get("/objectius/nou")
    def formulari_nou_objectiu():
        return render_template("nou_objectiu.html", valors={}, errors={})

    @app.post("/objectius/nou")
    def crear_objectiu_ruta():
        connexio = obtenir_connexio()
        valors = {
            "nom": request.form.get("nom", ""),
            "import_objectiu": request.form.get("import_objectiu", ""),
        }
        try:
            crear_objectiu(valors, connexio)
        except ErrorValidacio as exc:
            return render_template(
                "nou_objectiu.html", valors=valors, errors=exc.errors
            ), 400
        return redirect(
            url_for("llista_objectius", missatge="Objectiu creat correctament."),
            code=303,
        )

    def _valors_objectiu(objectiu: dict[str, Any]) -> dict[str, str]:
        return {
            "nom": objectiu["nom"],
            "import_objectiu": formatar_import_centims(objectiu["import_objectiu_centims"])
            .replace(" €", "")
            .replace(",", "."),
        }

    @app.get("/objectius/<int:objectiu_id>")
    def detall_objectiu(objectiu_id: int):
        connexio = obtenir_connexio()
        objectiu = obtenir_objectiu_per_id(objectiu_id, connexio)
        if objectiu is None:
            abort(404)
        return render_template(
            "detall_objectiu.html",
            objectiu=objectiu,
            aportacions=llistar_aportacions(objectiu_id, connexio),
            formatar_import_centims=formatar_import_centims,
            missatge_confirmacio=request.args.get("missatge"),
        )

    @app.get("/objectius/<int:objectiu_id>/editar")
    def formulari_editar_objectiu(objectiu_id: int):
        objectiu = obtenir_objectiu_per_id(objectiu_id, obtenir_connexio())
        if objectiu is None:
            abort(404)
        return render_template(
            "editar_objectiu.html",
            objectiu=objectiu,
            valors=_valors_objectiu(objectiu),
            errors={},
        )

    @app.post("/objectius/<int:objectiu_id>/editar")
    def editar_objectiu_ruta(objectiu_id: int):
        connexio = obtenir_connexio()
        objectiu = obtenir_objectiu_per_id(objectiu_id, connexio)
        if objectiu is None:
            abort(404)
        valors = {
            "nom": request.form.get("nom", ""),
            "import_objectiu": request.form.get("import_objectiu", ""),
        }
        try:
            actualitzar_objectiu(objectiu_id, valors, connexio)
        except ErrorValidacio as exc:
            return (
                render_template(
                    "editar_objectiu.html",
                    objectiu=objectiu,
                    valors=valors,
                    errors=exc.errors,
                ),
                400,
            )
        return redirect(
            url_for(
                "detall_objectiu",
                objectiu_id=objectiu_id,
                missatge="Objectiu modificat correctament.",
            ),
            code=303,
        )

    @app.get("/objectius/<int:objectiu_id>/eliminar")
    def confirmar_eliminacio_objectiu(objectiu_id: int):
        objectiu = obtenir_objectiu_per_id(objectiu_id, obtenir_connexio())
        if objectiu is None:
            abort(404)
        return render_template("eliminar_objectiu.html", objectiu=objectiu)

    @app.post("/objectius/<int:objectiu_id>/eliminar")
    def eliminar_objectiu_ruta(objectiu_id: int):
        connexio = obtenir_connexio()
        objectiu = obtenir_objectiu_per_id(objectiu_id, connexio)
        if objectiu is None:
            abort(404)
        eliminar_objectiu(objectiu_id, connexio)
        return redirect(
            url_for("llista_objectius", missatge="Objectiu eliminat correctament."),
            code=303,
        )

    @app.get("/objectius/<int:objectiu_id>/aportacions/nova")
    def formulari_nova_aportacio(objectiu_id: int):
        objectiu = obtenir_objectiu_per_id(objectiu_id, obtenir_connexio())
        if objectiu is None:
            abort(404)
        return render_template(
            "nova_aportacio.html", objectiu=objectiu, valors={}, errors={}
        )

    @app.post("/objectius/<int:objectiu_id>/aportacions/nova")
    def crear_aportacio_ruta(objectiu_id: int):
        connexio = obtenir_connexio()
        objectiu = obtenir_objectiu_per_id(objectiu_id, connexio)
        if objectiu is None:
            abort(404)
        valors = {
            "import": request.form.get("import", ""),
            "data": request.form.get("data", ""),
        }
        try:
            resultat = crear_aportacio(objectiu_id, valors, connexio)
        except ErrorValidacio as exc:
            return (
                render_template(
                    "nova_aportacio.html",
                    objectiu=objectiu,
                    valors=valors,
                    errors=exc.errors,
                ),
                400,
            )
        if resultat == -1:
            abort(404)
        return redirect(
            url_for(
                "detall_objectiu",
                objectiu_id=objectiu_id,
                missatge="Aportació registrada correctament.",
            ),
            code=303,
        )

    @app.get("/objectius/<int:objectiu_id>/aportacions/<int:aportacio_id>/eliminar")
    def confirmar_eliminacio_aportacio(objectiu_id: int, aportacio_id: int):
        connexio = obtenir_connexio()
        objectiu = obtenir_objectiu_per_id(objectiu_id, connexio)
        if objectiu is None:
            abort(404)
        aportacio = obtenir_aportacio_per_id(objectiu_id, aportacio_id, connexio)
        if aportacio is None:
            abort(404)
        return render_template(
            "eliminar_aportacio.html",
            objectiu=objectiu,
            aportacio=aportacio,
            formatar_import_centims=formatar_import_centims,
        )

    @app.post("/objectius/<int:objectiu_id>/aportacions/<int:aportacio_id>/eliminar")
    def eliminar_aportacio_ruta(objectiu_id: int, aportacio_id: int):
        connexio = obtenir_connexio()
        objectiu = obtenir_objectiu_per_id(objectiu_id, connexio)
        if objectiu is None:
            abort(404)
        if not eliminar_aportacio(objectiu_id, aportacio_id, connexio):
            abort(404)
        return redirect(
            url_for(
                "detall_objectiu",
                objectiu_id=objectiu_id,
                missatge="Aportació eliminada correctament.",
            ),
            code=303,
        )

    def _obtenir_categories_per_tipus(connexio):
        files = connexio.execute(
            "SELECT id, nom, tipus FROM Categoria ORDER BY id"
        ).fetchall()
        categories = [
            {"id": fila["id"], "nom": fila["nom"], "tipus": fila["tipus"]} for fila in files
        ]
        return {
            "DESPESA": [c for c in categories if c["tipus"] == "DESPESA"],
            "INGRES": [c for c in categories if c["tipus"] == "INGRES"],
        }

    def _render_formulari_moviment(
        plantilla: str,
        valors: dict[str, str],
        errors: dict[str, str],
        status: int = 200,
        **context: object,
    ):
        connexio = obtenir_connexio()
        categories_per_tipus = _obtenir_categories_per_tipus(connexio)
        tipus_seleccionat = valors.get("tipus", "DESPESA")
        if tipus_seleccionat not in categories_per_tipus:
            tipus_seleccionat = "DESPESA"
        return (
            render_template(
                plantilla,
                categories=categories_per_tipus[tipus_seleccionat],
                categories_per_tipus=categories_per_tipus,
                tipus_seleccionat=tipus_seleccionat,
                valors=valors,
                errors=errors,
                **context,
            ),
            status,
        )

    def _valors_formulari(moviment) -> dict[str, str]:
        return {
            "tipus": moviment["tipus"],
            "concepte": moviment["concepte"],
            "import": formatar_import_centims(moviment["import_centims"]).replace(" €", "").replace(",", "."),
            "categoria_id": str(moviment["categoria_id"]),
            "data": moviment["data"],
        }

    def _dades_formulari() -> dict[str, str]:
        return {
            "tipus": request.form.get("tipus", "").strip(),
            "concepte": request.form.get("concepte", ""),
            "import": request.form.get("import", ""),
            "categoria_id": request.form.get("categoria_id", "").strip(),
            "data": request.form.get("data", "").strip(),
        }

    @app.get("/moviments/nou")
    def formulari_nou_moviment():
        return _render_formulari_moviment("nou_moviment.html", {}, {})

    @app.post("/moviments/nou")
    def registrar_moviment():
        connexio = obtenir_connexio()
        valors = _dades_formulari()
        try:
            crear_moviment(valors, connexio)
        except ErrorValidacio as exc:
            return _render_formulari_moviment("nou_moviment.html", valors, exc.errors, 400)

        return redirect(
            url_for("pagina_principal", missatge="Moviment registrat correctament."), code=303
        )

    @app.get("/moviments/<int:moviment_id>/editar")
    def formulari_editar_moviment(moviment_id: int):
        moviment = obtenir_moviment_per_id(moviment_id, obtenir_connexio())
        if moviment is None:
            abort(404)
        return _render_formulari_moviment(
            "editar_moviment.html",
            _valors_formulari(moviment),
            {},
            moviment=moviment,
        )

    @app.post("/moviments/<int:moviment_id>/editar")
    def modificar_moviment(moviment_id: int):
        connexio = obtenir_connexio()
        moviment = obtenir_moviment_per_id(moviment_id, connexio)
        if moviment is None:
            abort(404)

        valors = _dades_formulari()
        try:
            actualitzar_moviment(moviment_id, valors, connexio)
        except ErrorValidacio as exc:
            return _render_formulari_moviment(
                "editar_moviment.html",
                valors,
                exc.errors,
                400,
                moviment=moviment,
            )

        return redirect(
            url_for("pagina_principal", missatge="Moviment modificat correctament."), code=303
        )

    @app.get("/moviments/<int:moviment_id>/eliminar")
    def confirmar_eliminacio_moviment(moviment_id: int):
        moviment = obtenir_moviment_per_id(moviment_id, obtenir_connexio())
        if moviment is None:
            abort(404)
        return render_template("eliminar_moviment.html", moviment=moviment)

    @app.post("/moviments/<int:moviment_id>/eliminar")
    def eliminar_moviment_ruta(moviment_id: int):
        connexio = obtenir_connexio()
        moviment = obtenir_moviment_per_id(moviment_id, connexio)
        if moviment is None:
            abort(404)

        eliminar_moviment(moviment_id, connexio)
        return redirect(
            url_for("pagina_principal", missatge="Moviment eliminat correctament."), code=303
        )

    return app
