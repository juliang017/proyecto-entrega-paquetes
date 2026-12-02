"""Pantallas que leen de vistas del esquema (requisito 6).

* Coordinación y Entregas: perfil de consulta (rol_conductor), que solo tiene
  SELECT sobre ``v_coordinacion_envio`` y ``v_detalle_direccion_paquete``.
* Paquetes por empresa: perfil de operación, por ``rol_empresa`` (SELECT
  sobre ``v_paquete``).
"""

from flask import Blueprint, render_template, request

from ..modelos import catalogos, vistas
from ..sesion import obtener_bd

bp = Blueprint("vistas", __name__)


@bp.get("/coordinacion")
def ver_coordinacion():
    """Lee de la vista v_coordinacion_envio."""
    placa = request.args.get("placa", "").strip()
    return render_template(
        "vistas/coordinacion.html",
        placa=placa,
        filas=vistas.coordinacion(obtener_bd(), placa),
    )


@bp.get("/entregas/<id_envio>")
def ver_entregas(id_envio):
    """Lee de la vista v_detalle_direccion_paquete."""
    return render_template(
        "vistas/entregas.html",
        id_envio=id_envio,
        filas=vistas.direcciones_de_envio(obtener_bd(), id_envio),
    )


@bp.get("/paquetes-empresa")
def ver_paquetes_empresa():
    """Lee de la vista v_paquete. La lista de empresas solo llena el <select>."""
    bd = obtener_bd()
    nit = request.args.get("nit", "").strip()[:11]
    return render_template(
        "vistas/paquetes_empresa.html",
        nit=nit,
        empresas=catalogos.empresas(bd),
        filas=vistas.paquetes_de_empresa(bd, nit) if nit else None,
    )
