"""Registrar un envío con sus paquetes: transacción (requisito 9).

El formulario trae los datos del envío y hasta ``MAX_PAQUETES`` filas de
paquetes. Las filas sin descripción ni peso se ignoran. La casilla
«forzar fallo» provoca un error a la mitad para demostrar el ROLLBACK.
"""

from flask import Blueprint, render_template, request

from ..modelos import catalogos, envio
from ..sesion import obtener_bd

bp = Blueprint("envios", __name__, url_prefix="/envios")

MAX_PAQUETES = 3
CAMPOS_PAQUETE = ("descripcion", "observacion", "peso", "es_fragil",
                  "empresa", "destinatario", "direccion")


@bp.get("/nuevo")
def nuevo():
    return _mostrar_formulario(formulario={})


@bp.post("/nuevo")
def registrar():
    formulario = request.form
    datos_envio = {
        "costo": formulario.get("costo"),
        "observacion": formulario.get("observacion"),
        "vehiculo": formulario.get("vehiculo"),
        "id_ruta": formulario.get("id_ruta"),
    }
    resultado = envio.registrar_envio_con_paquetes(
        obtener_bd(),
        datos_envio,
        _paquetes_del_formulario(formulario),
        forzar_fallo=formulario.get("forzar_fallo") == "si",
    )
    return _mostrar_formulario(formulario=formulario, resultado=resultado)


def _paquetes_del_formulario(formulario):
    """Arma la lista de paquetes a partir de los campos ``paquete-N-campo``."""
    paquetes = []
    for numero in range(1, MAX_PAQUETES + 1):
        paquete = {campo: formulario.get(f"paquete-{numero}-{campo}", "")
                   for campo in CAMPOS_PAQUETE}
        if paquete["descripcion"].strip() or paquete["peso"].strip():
            paquetes.append(paquete)
    return paquetes


def _mostrar_formulario(formulario, resultado=None):
    bd = obtener_bd()
    return render_template(
        "envios/nuevo.html",
        formulario=formulario,
        resultado=resultado,
        max_paquetes=MAX_PAQUETES,
        rutas=catalogos.rutas(bd),
        vehiculos=catalogos.vehiculos(bd),
        empresas=catalogos.empresas(bd),
        personas=catalogos.personas(bd),
        direcciones=catalogos.direcciones(bd),
        estados_permitidos=envio.ESTADOS_VEHICULO_PERMITIDOS,
    )
