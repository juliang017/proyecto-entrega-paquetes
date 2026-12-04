"""Conductores y sus jornadas: registrar, editar y cambiar de estado.

Los envíos de cada conductor se ven en Detalle (``consultas.ver_conductor``).
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import catalogos, conductor, horario
from ..sesion import obtener_bd

bp = Blueprint("conductores", __name__, url_prefix="/conductores")


@bp.get("/")
def listar():
    return _mostrar_lista({})


@bp.post("/")
def crear():
    try:
        filas = conductor.insertar(obtener_bd(), request.form)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        return _mostrar_lista(request.form), 400
    flash(f"Conductor registrado. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("conductores.listar"))


@bp.post("/<num_licencia>/estado")
def cambiar_estado(num_licencia):
    try:
        filas = conductor.cambiar_estado(obtener_bd(), num_licencia, request.form.get("estado"))
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
    else:
        flash(f"Estado del conductor actualizado. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("conductores.listar"))


@bp.get("/<num_licencia>/editar")
def editar(num_licencia):
    return _mostrar_edicion(num_licencia, formulario_jornada={})


@bp.post("/<num_licencia>/editar")
def actualizar(num_licencia):
    try:
        filas = conductor.actualizar(obtener_bd(), num_licencia, request.form)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        return _mostrar_edicion(num_licencia, formulario_jornada={}), 400
    flash(f"Conductor actualizado. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("conductores.editar", num_licencia=num_licencia))


@bp.post("/<num_licencia>/jornadas")
def crear_jornada(num_licencia):
    try:
        id_jornada, filas = horario.insertar(obtener_bd(), num_licencia, request.form,
                                             request.form.getlist("dias"))
    except ErrorAplicacion as error:
        flash(f"{error.mensaje} No se guardó ningún dato.", "error")
        return _mostrar_edicion(num_licencia, formulario_jornada=request.form), 400
    flash(
        f"Jornada {id_jornada} registrada. Filas afectadas: horario {filas['horario_conductor']}, "
        f"días {filas['dia_conductor']}.",
        "exito",
    )
    return redirect(url_for("conductores.editar", num_licencia=num_licencia))


@bp.get("/jornadas/<id_jornada>/editar")
def editar_jornada(id_jornada):
    jornada = horario.obtener(obtener_bd(), id_jornada)
    if jornada is None:
        abort(404)
    return render_template("conductores/jornada.html", jornada=jornada,
                           dias_semana=horario.DIAS_SEMANA)


@bp.post("/jornadas/<id_jornada>/editar")
def actualizar_jornada(id_jornada):
    bd = obtener_bd()
    jornada = horario.obtener(bd, id_jornada)
    if jornada is None:
        abort(404)
    try:
        filas = horario.actualizar(bd, id_jornada, request.form, request.form.getlist("dias"))
    except ErrorAplicacion as error:
        flash(f"{error.mensaje} No se guardó ningún cambio.", "error")
        return render_template("conductores/jornada.html", jornada=jornada,
                               dias_semana=horario.DIAS_SEMANA), 400
    flash(
        f"Jornada actualizada. Filas afectadas: horario {filas['horario_conductor']}, "
        f"días {filas['dia_conductor']}.",
        "exito",
    )
    return redirect(url_for("conductores.editar", num_licencia=jornada["id_conductor"]))


def _mostrar_lista(formulario):
    bd = obtener_bd()
    return render_template(
        "conductores/lista.html",
        conductores=conductor.listar(bd),
        personas=catalogos.personas_sin_conductor(bd),
        estados=catalogos.estados_conductor(bd),
        categorias=catalogos.categorias_licencia(bd),
        formulario=formulario,
    )


def _mostrar_edicion(num_licencia, formulario_jornada):
    bd = obtener_bd()
    registro = conductor.obtener(bd, num_licencia)
    if registro is None:
        abort(404)
    return render_template(
        "conductores/editar.html",
        conductor=registro,
        estados=catalogos.estados_conductor(bd),
        categorias=catalogos.categorias_licencia(bd),
        jornadas=horario.jornadas(bd, num_licencia),
        dias_semana=horario.DIAS_SEMANA,
        formulario_jornada=formulario_jornada,
    )
