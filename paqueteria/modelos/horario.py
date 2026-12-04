"""Jornadas de los conductores: horario_conductor y sus días (dia_conductor).

Una jornada tiene hora de inicio, hora de fin y uno o más días. Registrarla
toca dos tablas, así que va en una transacción.

Permisos (Scripts/vistas_esquema_5.sql): ``rol_administrador_operativo``
tiene INSERT y UPDATE sobre las dos tablas, pero ningún rol tiene DELETE.
Por eso, al editar los días:

* un día que se quita y uno que se agrega se resuelven con un UPDATE
  (se cambia un día por otro);
* los días que solo se agregan, con INSERT;
* si se quitan más días de los que se agregan, la edición se rechaza.

Reglas de la aplicación (el esquema no tiene CHECK para esto):

* la hora de fin debe ser posterior a la de inicio;
* la jornada debe tener al menos un día;
* un conductor no puede tener dos jornadas que se crucen el mismo día.

El código de la jornada sigue el formato de poblar_5.sql: «JOR-01», «JOR-02»...
"""

import re

from ..errores import DatoInvalido, ReglaNegocioError
from .utilidades import obligatorio

DIAS_SEMANA = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")

SQL_JORNADAS_DE_CONDUCTOR = """
    SELECT h.id_jornada,
           h.hora_inicio,
           h.hora_fin,
           GROUP_CONCAT(d.dia
             ORDER BY FIELD(d.dia, 'Lunes', 'Martes', 'Miércoles', 'Jueves',
                                   'Viernes', 'Sábado', 'Domingo')
             SEPARATOR ', ') AS dias
    FROM horario_conductor h
    LEFT JOIN dia_conductor d ON d.id_jornada = h.id_jornada
    WHERE h.id_conductor = %s
    GROUP BY h.id_jornada, h.hora_inicio, h.hora_fin
    ORDER BY h.hora_inicio ASC, h.id_jornada ASC
"""

SQL_OBTENER_JORNADA = """
    SELECT id_jornada, hora_inicio, hora_fin, id_conductor
    FROM horario_conductor
    WHERE id_jornada = %s
"""

SQL_DIAS_DE_JORNADA = """
    SELECT dia
    FROM dia_conductor
    WHERE id_jornada = %s
"""

# Siguiente número para el código «JOR-NN».
SQL_SIGUIENTE_NUMERO = """
    SELECT COALESCE(MAX(CAST(SUBSTRING(id_jornada, 5) AS UNSIGNED)), 0) + 1 AS siguiente
    FROM horario_conductor
    WHERE LEFT(id_jornada, 4) = 'JOR-'
"""

# ¿Otra jornada del mismo conductor, ese día, que se cruce con [inicio, fin)?
SQL_CRUCES_EN_DIA = """
    SELECT COUNT(*) AS total
    FROM horario_conductor h
    JOIN dia_conductor d ON d.id_jornada = h.id_jornada
    WHERE h.id_conductor = %s
      AND h.id_jornada <> %s
      AND d.dia = %s
      AND h.hora_inicio < %s
      AND h.hora_fin > %s
"""

SQL_INSERTAR_JORNADA = """
    INSERT INTO horario_conductor (id_jornada, hora_inicio, hora_fin, id_conductor)
    VALUES (%s, %s, %s, %s)
"""

SQL_ACTUALIZAR_JORNADA = """
    UPDATE horario_conductor
    SET hora_inicio = %s,
        hora_fin = %s
    WHERE id_jornada = %s
"""

SQL_INSERTAR_DIA = """
    INSERT INTO dia_conductor (id_jornada, dia)
    VALUES (%s, %s)
"""

SQL_CAMBIAR_DIA = """
    UPDATE dia_conductor
    SET dia = %s
    WHERE id_jornada = %s
      AND dia = %s
"""


def jornadas(bd, num_licencia):
    return bd.consultar(SQL_JORNADAS_DE_CONDUCTOR, (num_licencia,))


def obtener(bd, id_jornada):
    jornada = bd.consultar_uno(SQL_OBTENER_JORNADA, (id_jornada,))
    if jornada is not None:
        jornada["dias"] = [f["dia"] for f in bd.consultar(SQL_DIAS_DE_JORNADA, (id_jornada,))]
    return jornada


def insertar(bd, num_licencia, datos, dias):
    """Crea la jornada y sus días. Devuelve (id_jornada, filas por tabla)."""
    inicio, fin, dias = _validar(datos, dias)
    with bd.transaccion() as tx:
        numero = tx.consultar_uno(SQL_SIGUIENTE_NUMERO)["siguiente"]
        id_jornada = f"JOR-{int(numero):02d}"
        _sin_cruces(tx, num_licencia, id_jornada, inicio, fin, dias)
        filas_horario = tx.ejecutar(SQL_INSERTAR_JORNADA, (id_jornada, inicio, fin, num_licencia))
        filas_dias = sum(tx.ejecutar(SQL_INSERTAR_DIA, (id_jornada, dia)) for dia in dias)
    return id_jornada, {"horario_conductor": filas_horario, "dia_conductor": filas_dias}


def actualizar(bd, id_jornada, datos, dias):
    """Cambia horas y días sin DELETE (ver docstring del módulo)."""
    inicio, fin, dias = _validar(datos, dias)
    with bd.transaccion() as tx:
        actual = tx.consultar_uno(SQL_OBTENER_JORNADA, (id_jornada,))
        if actual is None:
            raise ReglaNegocioError("La jornada no existe.")
        existentes = [f["dia"] for f in tx.consultar(SQL_DIAS_DE_JORNADA, (id_jornada,))]
        quitados = [d for d in existentes if d not in dias]
        agregados = [d for d in dias if d not in existentes]
        if len(quitados) > len(agregados):
            raise ReglaNegocioError(
                "No se pueden quitar días de una jornada, solo cambiarlos por otros o "
                "agregar nuevos. Si el conductor ya no trabaja esos días, cree otra jornada."
            )
        _sin_cruces(tx, actual["id_conductor"], id_jornada, inicio, fin, dias)

        filas_horario = tx.ejecutar(SQL_ACTUALIZAR_JORNADA, (inicio, fin, id_jornada))
        filas_dias = 0
        for viejo, nuevo in zip(quitados, agregados):
            filas_dias += tx.ejecutar(SQL_CAMBIAR_DIA, (nuevo, id_jornada, viejo))
        for nuevo in agregados[len(quitados):]:
            filas_dias += tx.ejecutar(SQL_INSERTAR_DIA, (id_jornada, nuevo))
    return {"horario_conductor": filas_horario, "dia_conductor": filas_dias}


def _validar(datos, dias):
    inicio = _hora(datos.get("hora_inicio"), "hora de inicio")
    fin = _hora(datos.get("hora_fin"), "hora de fin")
    if fin <= inicio:
        raise DatoInvalido("La hora de fin debe ser posterior a la hora de inicio.")
    dias = [d for d in DIAS_SEMANA if d in dias]
    if not dias:
        raise DatoInvalido("Escoja al menos un día para la jornada.")
    return inicio, fin, dias


def _sin_cruces(tx, num_licencia, id_jornada, inicio, fin, dias):
    for dia in dias:
        cruces = tx.consultar_uno(SQL_CRUCES_EN_DIA, (num_licencia, id_jornada, dia, fin, inicio))
        if cruces["total"]:
            raise ReglaNegocioError(
                f"El conductor ya tiene otra jornada el {dia.lower()} que se cruza con ese horario."
            )


def _hora(valor, nombre):
    """«HH:MM» del <input type="time"> → «HH:MM:00» para la columna TIME."""
    valor = obligatorio(valor, nombre)
    if not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9](:[0-5][0-9])?", valor):
        raise DatoInvalido(f"La {nombre} no es válida.")
    return valor if len(valor) == 8 else f"{valor}:00"
