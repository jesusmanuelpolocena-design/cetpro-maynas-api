from datetime import date, datetime
import os
import random
import re
import secrets
from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

# Permite el frontend publicado y sus vistas previas sin bloquear peticiones de API.
CORS(
    app,
    resources={r"/*": {"origins": "*"}},
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Requested-With"],
)

# Configuración de conexión a MySQL (usa variables de entorno si existen)
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'port': int(os.environ.get('DB_PORT', 3306)),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', 'COMPUTO27'),
    'database': os.environ.get('DB_NAME', 'defaultdb'),
    'connection_timeout': 10,
}

if os.environ.get('DB_SSL_CA'):
    DB_CONFIG['ssl_ca'] = os.environ.get('DB_SSL_CA')
    DB_CONFIG['ssl_verify_cert'] = True

MODULOS_POR_CARRERA = {
    1: [
        "MÓDULO I: MANTENIMIENTO Y REPARACIÓN DE SISTEMAS INFORMÁTICOS Y DE SERVICIO FUNCIONAL.",
        "MÓDULO II: CONTROL DE RIESGOS Y ADMINISTRACIÓN DE CENTRO DE PROCESAMIENTO DE DATOS (CPD)",
        "MÓDULO III: DESARROLLO DE SISTEMAS DE TI Y BASE DE DATOS",
        "MÓDULO IV: ADMINISTRACIÓN DE PLATAFORMAS TI",
    ],
    2: [
        "MÓDULO I: ORGANIZACIÓN Y GESTIÓN DEL ÁREA DE COCINA",
        "MÓDULO II: GESTIÓN DE INSUMOS DEL ÁREA DE COCINA",
        "MÓDULO III: PREPARACIONES CULINARIAS",
        "MÓDULO IV: SERVICIOS GASTRONÓMICOS",
    ],
    3: [
        "MÓDULO I: CORTES, BARBERÍA, PEINADOS Y POSTIZOS",
        "MÓDULO II: TRATAMIENTO CAPILAR, TINTURACIÓN, ONDULACIÓN Y LACEADO",
        "MÓDULO III: MAQUILLAJE INTEGRAL",
        "MÓDULO IV: MANICURE Y PEDICURE",
    ],
    4: [
        "MÓDULO I: CONTROL DE CALIDAD DE LA PRODUCCIÓN DE PRENDAS DE VESTIR",
        "MÓDULO II: TÉCNICAS DE TRAZADO, TENDIDO Y CORTE DE PRENDAS DE VESTIR.",
        "MÓDULO III: TÉCNICAS DE CONFECCIÓN DE PRENDAS DE VESTIR",
        "MÓDULO IV: TÉCNICAS DE PROCESO DE ACABADOS EN PRENDAS DE VESTIR",
    ],
    5: [
        "MÓDULO I: DIBUJO DE PLANOS EN SOLDADURA",
        "MÓDULO II: HABILITADO DE MATERIALES EN SOLDADURA",
        "MÓDULO III: PROCESOS DE SOLDADURA I",
        "MÓDULO IV: PROCESOS DE SOLDADURA II",
    ],
    6: [
        "MÓDULO I: MANTENIMIENTO DE MOTORES DE COMBUSTIÓN INTERNA Y AFINAMIENTO DE MOTORES GASOLINEROS Y FULL INYECCIÓN",
        "MÓDULO II: DIAGNÓSTICO Y MANTENIMIENTO DE SISTEMAS PRINCIPALES; ALIMENTACIÓN, REFRIGERACIÓN, LUBRICACIÓN, DISTRIBUCIÓN DEL MOTOR",
        "MÓDULO III: MANTENIMIENTO DEL SISTEMA ELÉCTRICO CARGA ARRANQUE Y CIRCUITOS AUXILIARES ELÉCTRICOS",
        "MÓDULO IV: MANTENIMIENTO Y REPARACIÓN DEL SISTEMA DE TRANSMISIÓN, SUSPENSIÓN, FRENO Y DIRECCIÓN.",
    ],
    7: [
        "MÓDULO I: ACONDICIONAMIENTO, MEZCLADO Y TÉCNICAS DE BIOTECNOLOGÍA EN PRODUCTOS DE PANADERÍA Y PASTELERÍA",
        "MÓDULO II: TÉCNICAS DE FORMADO, TRATAMIENTO TÉRMICO Y PRESENTACIÓN DE PRODUCTOS DE PANADERÍA Y PASTELERÍA",
        "MÓDULO III: ACABADOS DE PRODUCTOS DE PANIFICACIÓN",
        "MÓDULO IV: ENVASADO Y CONTROL DE CALIDAD DE PRODUCTOS DE PANIFICACIÓN INDUSTRIAL",
    ],
    8: [
        "MÓDULO I: IMPLEMENTACIÓN Y OPERATIVIDAD DE SISTEMAS ELÉCTRICOS",
        "MÓDULO II: INSTALACIÓN Y MANTENIMIENTO DE SISTEMAS ELÉCTRICOS Y ELECTRÓNICOS.",
        "MÓDULO III: INSTALACIÓN Y MANTENIMIENTO DE SUMINISTRO ELÉCTRICO I",
        "MÓDULO IV: INSTALACIÓN Y MANTENIMIENTO DE SUMINISTRO ELÉCTRICO I",
    ],
    9: [
        "MÓDULO 1: PROCESOS DE CONTABILIDAD Y FINANZAS I.",
        "MÓDULO 2: PROCESOS DE CONTABILIDAD Y FINANZAS II.",
    ],
    10: [
        "MÓDULO 1: REDACCIÓN Y TRÁMITE DOCUMENTARIO",
        "MÓDULO 2: PROCESAMIENTO Y ARCHIVO DOCUMENTARIO",
    ],
    11: [
        "MÓDULO 1: ACTIVIDADES DE ALMACENAMIENTO",
        "MÓDULO 2: ALMACENAMIENTO DE LOS PRODUCTOS",
    ],
    12: [
        "MÓDULO 1: TÉCNICAS BÁSICAS DE CONFECCIÓN DE ARTÍCULOS DE CUERO Y MARROQUINERÍA",
        "MÓDULO 2: ARMADO Y ACABADO DE ARTÍCULOS DE CUERO Y MARROQUINERÍA",
    ],
    13: [
        "MÓDULO 1: ORGANIZACIÓN PARA EL SERVICIO HOSTELERO.",
        "MÓDULO 2: ATENCIÓN Y GESTIÓN HOSTELERA",
    ],
}

CONFIGURACION_PUBLICA_POR_DEFECTO = {
    'fecha_inicio_matricula': None,
    'fecha_fin_matricula': None,
    'anuncio_titulo': '',
    'anuncio_contenido': '',
    'anuncio_activo': False,
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


_migracion_completada = False


def ejecutar_migracion_esquema():
    """Crea las tablas y columnas usadas por el panel en bases antiguas."""
    global _migracion_completada
    if _migracion_completada:
        return None

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS modulos_carrera (
                id_modulo INT AUTO_INCREMENT PRIMARY KEY,
                id_carrera INT NOT NULL,
                nombre_modulo VARCHAR(500) NOT NULL,
                FOREIGN KEY (id_carrera) REFERENCES carreras(id_carrera) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS docentes (
                id_docente INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(150) NOT NULL UNIQUE,
                cargo VARCHAR(100) NOT NULL,
                especialidad VARCHAR(180) NOT NULL,
                turno VARCHAR(60) NULL,
                activo BOOLEAN NOT NULL DEFAULT TRUE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS configuracion_sitio (
                id_configuracion TINYINT PRIMARY KEY,
                fecha_inicio_matricula DATE NULL,
                fecha_fin_matricula DATE NULL,
                anuncio_titulo VARCHAR(120) NOT NULL DEFAULT '',
                anuncio_contenido TEXT NOT NULL,
                anuncio_activo BOOLEAN NOT NULL DEFAULT FALSE,
                fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            INSERT INTO configuracion_sitio (id_configuracion, anuncio_contenido)
            VALUES (1, '')
            ON DUPLICATE KEY UPDATE id_configuracion = VALUES(id_configuracion)
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS solicitudes_inscripcion (
                id_solicitud INT AUTO_INCREMENT PRIMARY KEY,
                codigo_seguimiento VARCHAR(20) NOT NULL UNIQUE,
                nombres VARCHAR(100) NOT NULL,
                apellidos VARCHAR(100) NOT NULL,
                correo VARCHAR(150) NOT NULL,
                telefono VARCHAR(20) NOT NULL,
                id_carrera INT NOT NULL,
                id_turno INT NOT NULL,
                modulo VARCHAR(500) NULL,
                mensaje TEXT NULL,
                estado ENUM('Recibida', 'En revisión', 'Contactado', 'Cerrada', 'Aprobada', 'Rechazada')
                    NOT NULL DEFAULT 'Recibida',
                fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_carrera) REFERENCES carreras(id_carrera),
                FOREIGN KEY (id_turno) REFERENCES secciones_turnos(id_turno)
            )
        """)

        def columna_existe(tabla, columna):
            cursor.execute("""
                SELECT 1 FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s AND COLUMN_NAME = %s
            """, (tabla, columna))
            return cursor.fetchone() is not None

        if not columna_existe('secciones_turnos', 'activo'):
            cursor.execute("""
                ALTER TABLE secciones_turnos
                ADD COLUMN activo BOOLEAN NOT NULL DEFAULT TRUE
            """)
        cursor.execute("""
            ALTER TABLE secciones_turnos
            MODIFY COLUMN nombre_turno VARCHAR(100) NOT NULL
        """)

        for columna, definicion in (
            ('modalidad', "VARCHAR(50) NOT NULL DEFAULT 'Presencial'"),
            ('certificacion', "VARCHAR(250) NOT NULL DEFAULT ''"),
        ):
            if not columna_existe('carreras', columna):
                cursor.execute(f"ALTER TABLE carreras ADD COLUMN {columna} {definicion}")

        if columna_existe('solicitudes_inscripcion', 'modulo') is False:
            cursor.execute("""
                ALTER TABLE solicitudes_inscripcion
                ADD COLUMN modulo VARCHAR(500) NULL AFTER id_turno
            """)

        cursor.execute("""
            ALTER TABLE solicitudes_inscripcion
            MODIFY COLUMN estado ENUM(
                'Recibida', 'En revisión', 'Contactado', 'Cerrada', 'Aprobada', 'Rechazada'
            ) NOT NULL DEFAULT 'Recibida'
        """)

        conn.commit()
        _migracion_completada = True
        print("Migración automática del esquema completada.", flush=True)
        return None
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        print(f"ADVERTENCIA: no se pudo ejecutar la migración automática: {err}", flush=True)
        return str(err)
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


ejecutar_migracion_esquema()


@app.before_request
def intentar_migracion_antes_de_responder():
    ejecutar_migracion_esquema()


def validar_acceso_personal():
    usuario_configurado = os.environ.get('PANEL_PERSONAL_USUARIO')
    clave_configurada = os.environ.get('PANEL_PERSONAL_CLAVE')
    if not usuario_configurado or not clave_configurada:
        return jsonify({'error': 'El acceso de personal no está configurado en el servidor.'}), 503

    credenciales = request.authorization
    if (
        not credenciales
        or credenciales.type.lower() != 'basic'
        or not secrets.compare_digest(credenciales.username or '', usuario_configurado)
        or not secrets.compare_digest(credenciales.password or '', clave_configurada)
    ):
        return jsonify({'error': 'Usuario o contraseña incorrectos.'}), 401

    return None


def serializar_configuracion_publica(configuracion):
    if not configuracion:
        return CONFIGURACION_PUBLICA_POR_DEFECTO.copy()

    resultado = dict(configuracion)
    for campo in ('fecha_inicio_matricula', 'fecha_fin_matricula'):
        if resultado.get(campo):
            resultado[campo] = resultado[campo].isoformat()
    resultado['anuncio_activo'] = bool(resultado.get('anuncio_activo'))
    return resultado


def obtener_configuracion_publica(cursor):
    cursor.execute(
        """
        SELECT fecha_inicio_matricula, fecha_fin_matricula,
               anuncio_titulo, anuncio_contenido, anuncio_activo
        FROM configuracion_sitio
        WHERE id_configuracion = 1
        """
    )
    return serializar_configuracion_publica(cursor.fetchone())


def validar_datos_carrera(datos):
    if not isinstance(datos, dict):
        return None, 'Envía los datos de la carrera en un formato válido.'

    carrera = {
        'nombre': str(datos.get('nombre') or '').strip(),
        'ciclo': str(datos.get('ciclo') or '').strip().upper(),
        'duracion': str(datos.get('duracion') or '').strip(),
        'modalidad': str(datos.get('modalidad') or 'Presencial').strip(),
        'certificacion': str(datos.get('certificacion') or '').strip(),
        'descripcion': str(datos.get('descripcion') or '').strip(),
        'requisitos': str(datos.get('requisitos') or '').strip(),
        'perfil_egresado': str(datos.get('perfil_egresado') or '').strip(),
        'estado': str(datos.get('estado') or 'publicada').strip(),
    }

    if not carrera['nombre'] or len(carrera['nombre']) > 120:
        return None, 'El nombre de la carrera es obligatorio y admite hasta 120 caracteres.'
    if carrera['ciclo'] not in ('TECNICO', 'AUXILIAR TECNICO'):
        return None, 'Selecciona un ciclo válido.'
    if not carrera['duracion'] or len(carrera['duracion']) > 50:
        return None, 'La duración es obligatoria y admite hasta 50 caracteres.'
    if not carrera['modalidad'] or len(carrera['modalidad']) > 50:
        return None, 'La modalidad es obligatoria y admite hasta 50 caracteres.'
    if len(carrera['certificacion']) > 250:
        return None, 'La certificación admite hasta 250 caracteres.'
    for campo in ('descripcion', 'requisitos', 'perfil_egresado'):
        if not carrera[campo] or len(carrera[campo]) > 5000:
            return None, 'Completa descripción, requisitos y perfil (máximo 5000 caracteres por campo).'
    if carrera['estado'] not in ('publicada', 'inactiva'):
        return None, 'El estado de publicación no es válido.'

    modulos_recibidos = datos.get('modulos')
    if not isinstance(modulos_recibidos, list):
        return None, 'Los módulos deben enviarse como una lista.'
    modulos = []
    for modulo in modulos_recibidos:
        nombre_modulo = str(modulo or '').strip()
        if not nombre_modulo or len(nombre_modulo) > 500:
            return None, 'Cada módulo debe tener nombre y admitir hasta 500 caracteres.'
        if nombre_modulo not in modulos:
            modulos.append(nombre_modulo)
    if not modulos:
        return None, 'Agrega al menos un módulo a la carrera.'

    turnos_recibidos = datos.get('turnos')
    if not isinstance(turnos_recibidos, list):
        return None, 'Los turnos deben enviarse como una lista.'
    turnos = []
    nombres_turno = set()
    for turno in turnos_recibidos:
        if not isinstance(turno, dict):
            return None, 'Cada turno debe incluir nombre y cantidad de vacantes.'
        nombre_turno = str(turno.get('nombre_turno') or '').strip()
        if not nombre_turno or len(nombre_turno) > 100:
            return None, 'Cada turno debe tener nombre y admitir hasta 100 caracteres.'
        valor_vacantes = turno.get('vacantes')
        if isinstance(valor_vacantes, bool) or (
            isinstance(valor_vacantes, float) and not valor_vacantes.is_integer()
        ):
            return None, 'La cantidad de vacantes de cada turno debe ser un número entero.'
        try:
            vacantes = int(valor_vacantes)
        except (TypeError, ValueError):
            return None, 'La cantidad de vacantes de cada turno debe ser un número entero.'
        if vacantes < 0 or vacantes > 10000:
            return None, 'Las vacantes deben estar entre 0 y 10000.'
        clave_turno = nombre_turno.casefold()
        if clave_turno in nombres_turno:
            return None, 'No repitas el mismo turno en una carrera.'
        nombres_turno.add(clave_turno)
        turnos.append({'nombre_turno': nombre_turno, 'vacantes': vacantes})
    if carrera['estado'] == 'publicada' and not turnos:
        return None, 'Agrega al menos un turno antes de publicar la carrera.'

    carrera['modulos'] = modulos
    carrera['turnos'] = turnos
    return carrera, None


def guardar_modulos_y_turnos(cursor, id_carrera, modulos, turnos):
    cursor.execute("DELETE FROM modulos_carrera WHERE id_carrera = %s", (id_carrera,))
    if modulos:
        cursor.executemany(
            "INSERT INTO modulos_carrera (id_carrera, nombre_modulo) VALUES (%s, %s)",
            [(id_carrera, modulo) for modulo in modulos]
        )

    cursor.execute(
        "UPDATE secciones_turnos SET activo = FALSE WHERE id_carrera = %s",
        (id_carrera,)
    )
    for turno in turnos:
        cursor.execute(
            """
            SELECT id_turno
            FROM secciones_turnos
            WHERE id_carrera = %s AND nombre_turno = %s
            LIMIT 1
            """,
            (id_carrera, turno['nombre_turno'])
        )
        existente = cursor.fetchone()
        if existente:
            cursor.execute(
                """
                UPDATE secciones_turnos
                SET vacantes = %s, activo = TRUE
                WHERE id_turno = %s
                """,
                (turno['vacantes'], existente['id_turno'])
            )
        else:
            cursor.execute(
                """
                INSERT INTO secciones_turnos (id_carrera, nombre_turno, vacantes, activo)
                VALUES (%s, %s, %s, TRUE)
                """,
                (id_carrera, turno['nombre_turno'], turno['vacantes'])
            )


def consultar_carreras(cursor, incluir_inactivas=False):
    condicion = "" if incluir_inactivas else "WHERE estado = 'publicada'"
    cursor.execute(
        f"SELECT * FROM carreras {condicion} ORDER BY id_carrera ASC"
    )
    carreras = cursor.fetchall()
    for carrera in carreras:
        try:
            cursor.execute(
                """
                SELECT nombre_modulo
                FROM modulos_carrera
                WHERE id_carrera = %s
                ORDER BY id_modulo ASC
                """,
                (carrera['id_carrera'],)
            )
            modulos = [fila['nombre_modulo'] for fila in cursor.fetchall()]
        except mysql.connector.Error as err:
            if err.errno != 1146:
                raise
            modulos = []
        carrera['modulos'] = modulos or MODULOS_POR_CARRERA.get(carrera['id_carrera'], [])
        if not carrera.get('modalidad'):
            carrera['modalidad'] = 'Presencial'
        if not carrera.get('certificacion'):
            tipo = 'Técnico' if carrera['ciclo'] == 'TECNICO' else 'Auxiliar Técnico'
            carrera['certificacion'] = f"Certificado de {tipo} en {carrera['nombre']}"
        try:
            cursor.execute(
                """
                SELECT id_turno, nombre_turno, vacantes
                FROM secciones_turnos
                WHERE id_carrera = %s AND activo = TRUE
                ORDER BY id_turno ASC
                """,
                (carrera['id_carrera'],)
            )
        except mysql.connector.Error as err:
            if err.errno != 1054:
                raise
            cursor.execute(
                """
                SELECT id_turno, nombre_turno, vacantes
                FROM secciones_turnos
                WHERE id_carrera = %s
                ORDER BY id_turno ASC
                """,
                (carrera['id_carrera'],)
            )
        carrera['turnos'] = cursor.fetchall()
    return carreras


def validar_datos_docente(datos):
    if not isinstance(datos, dict):
        return None, 'Envía los datos del docente en un formato válido.'
    docente = {
        'nombre': str(datos.get('nombre') or '').strip(),
        'cargo': str(datos.get('cargo') or '').strip(),
        'especialidad': str(datos.get('especialidad') or '').strip(),
        'turno': str(datos.get('turno') or '').strip() or None,
    }
    if not docente['nombre'] or len(docente['nombre']) > 150:
        return None, 'El nombre es obligatorio y admite hasta 150 caracteres.'
    if not docente['cargo'] or len(docente['cargo']) > 100:
        return None, 'El cargo es obligatorio y admite hasta 100 caracteres.'
    if not docente['especialidad'] or len(docente['especialidad']) > 180:
        return None, 'La especialidad es obligatoria y admite hasta 180 caracteres.'
    if docente['turno'] and len(docente['turno']) > 60:
        return None, 'El turno admite hasta 60 caracteres.'
    return docente, None


# ---------------------------------------------------------
# 0. COMPROBACIÓN DE ESTADO DEL SERVIDOR
# ---------------------------------------------------------
@app.route('/', methods=['GET'])
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'estado': 'ok', 'mensaje': 'API funcionando correctamente'}), 200


@app.route('/api/diagnostico-base-datos', methods=['GET'])
def diagnostico_base_datos():
    error_migracion = ejecutar_migracion_esquema()
    conn = None
    cursor = None
    tablas = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT TABLE_NAME
            FROM information_schema.TABLES
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME IN (
                  'carreras', 'secciones_turnos', 'modulos_carrera',
                  'docentes', 'configuracion_sitio', 'solicitudes_inscripcion'
              )
            ORDER BY TABLE_NAME
        """)
        tablas = [fila[0] for fila in cursor.fetchall()]
        faltantes = sorted(set([
            'carreras', 'secciones_turnos', 'modulos_carrera',
            'docentes', 'configuracion_sitio', 'solicitudes_inscripcion'
        ]) - set(tablas))
        return jsonify({
            'conexion': 'ok',
            'tablas_encontradas': tablas,
            'tablas_faltantes': faltantes,
            'migracion': 'completada' if not error_migracion else 'fallida',
            'detalle_migracion': error_migracion,
        }), 200
    except mysql.connector.Error as err:
        return jsonify({
            'conexion': 'fallida',
            'migracion': 'fallida',
            'detalle_migracion': str(err),
        }), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/api/personal/login', methods=['POST'])
def login_personal():
    error_acceso = validar_acceso_personal()
    if error_acceso:
        return error_acceso
    return jsonify({'mensaje': 'Acceso autorizado.'}), 200


@app.route('/api/configuracion-publica', methods=['GET'])
def obtener_configuracion_sitio():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        return jsonify(obtener_configuracion_publica(cursor)), 200
    except mysql.connector.Error as err:
        print("ERROR MYSQL EN GET /api/configuracion-publica:", repr(err), flush=True)
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/api/configuracion-publica', methods=['PUT'])
def actualizar_configuracion_sitio():
    error_acceso = validar_acceso_personal()
    if error_acceso:
        return error_acceso

    datos = request.get_json(silent=True) or {}
    fecha_inicio = datos.get('fecha_inicio_matricula') or None
    fecha_fin = datos.get('fecha_fin_matricula') or None
    anuncio_titulo = str(datos.get('anuncio_titulo') or '').strip()
    anuncio_contenido = str(datos.get('anuncio_contenido') or '').strip()
    anuncio_activo = datos.get('anuncio_activo') is True

    try:
        fecha_inicio = datetime.strptime(fecha_inicio, '%Y-%m-%d').date() if fecha_inicio else None
        fecha_fin = datetime.strptime(fecha_fin, '%Y-%m-%d').date() if fecha_fin else None
    except (TypeError, ValueError):
        return jsonify({'error': 'Las fechas deben tener un formato válido.'}), 400

    if fecha_inicio and fecha_fin and fecha_fin < fecha_inicio:
        return jsonify({'error': 'La fecha de cierre no puede ser anterior a la fecha de inicio.'}), 400
    if len(anuncio_titulo) > 120 or len(anuncio_contenido) > 2000:
        return jsonify({'error': 'El título admite hasta 120 caracteres y el anuncio hasta 2000.'}), 400
    if anuncio_activo and not anuncio_contenido:
        return jsonify({'error': 'Escribe el contenido del anuncio antes de publicarlo.'}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO configuracion_sitio
                (id_configuracion, fecha_inicio_matricula, fecha_fin_matricula,
                 anuncio_titulo, anuncio_contenido, anuncio_activo)
            VALUES (1, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                fecha_inicio_matricula = VALUES(fecha_inicio_matricula),
                fecha_fin_matricula = VALUES(fecha_fin_matricula),
                anuncio_titulo = VALUES(anuncio_titulo),
                anuncio_contenido = VALUES(anuncio_contenido),
                anuncio_activo = VALUES(anuncio_activo)
            """,
            (
                fecha_inicio,
                fecha_fin,
                anuncio_titulo,
                anuncio_contenido,
                anuncio_activo
            )
        )
        conn.commit()
        cursor.close()
        cursor = conn.cursor(dictionary=True)
        return jsonify(obtener_configuracion_publica(cursor)), 200
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        print("ERROR MYSQL EN PUT /api/configuracion-publica:", repr(err), flush=True)
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ---------------------------------------------------------
# 1. ENDPOINT PÚBLICO: Obtener catálogo de carreras (RF-02, RF-03)
# ---------------------------------------------------------
@app.route('/api/carreras', methods=['GET'])
def obtener_carreras():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        return jsonify(consultar_carreras(cursor)), 200

    except mysql.connector.Error as err:
        print("ERROR MYSQL EN /api/carreras:", repr(err), flush=True)
        return jsonify({'error': f'Error de conexión o consulta en MySQL: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/api/personal/carreras', methods=['GET', 'POST'])
def gestionar_carreras():
    error_acceso = validar_acceso_personal()
    if error_acceso:
        return error_acceso

    if request.method == 'POST':
        carrera, error_validacion = validar_datos_carrera(request.get_json(silent=True) or {})
        if error_validacion:
            return jsonify({'error': error_validacion}), 400

        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                """
                INSERT INTO carreras
                    (nombre, ciclo, descripcion, duracion, modalidad, certificacion,
                     requisitos, perfil_egresado, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    carrera['nombre'], carrera['ciclo'], carrera['descripcion'],
                    carrera['duracion'], carrera['modalidad'], carrera['certificacion'],
                    carrera['requisitos'], carrera['perfil_egresado'], carrera['estado']
                )
            )
            id_carrera = cursor.lastrowid
            guardar_modulos_y_turnos(cursor, id_carrera, carrera['modulos'], carrera['turnos'])
            conn.commit()
            return jsonify({'mensaje': 'Carrera creada correctamente.', 'id_carrera': id_carrera}), 201
        except mysql.connector.IntegrityError:
            if conn:
                conn.rollback()
            return jsonify({'error': 'No se pudo guardar la carrera por un conflicto con los datos existentes.'}), 409
        except mysql.connector.Error as err:
            if conn:
                conn.rollback()
            print("ERROR MYSQL EN POST /api/personal/carreras:", repr(err), flush=True)
            return jsonify({'error': f'Error de base de datos: {err}'}), 500
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        return jsonify(consultar_carreras(cursor, incluir_inactivas=True)), 200
    except mysql.connector.Error as err:
        print("ERROR MYSQL EN GET /api/personal/carreras:", repr(err), flush=True)
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/api/personal/carreras/<int:id_carrera>', methods=['PUT', 'DELETE'])
def gestionar_carrera(id_carrera):
    error_acceso = validar_acceso_personal()
    if error_acceso:
        return error_acceso

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id_carrera FROM carreras WHERE id_carrera = %s", (id_carrera,))
        if not cursor.fetchone():
            return jsonify({'error': 'No se encontró la carrera solicitada.'}), 404

        if request.method == 'DELETE':
            cursor.execute(
                "UPDATE carreras SET estado = 'inactiva' WHERE id_carrera = %s",
                (id_carrera,)
            )
            conn.commit()
            return jsonify({'mensaje': 'Carrera retirada de la oferta pública.'}), 200

        carrera, error_validacion = validar_datos_carrera(request.get_json(silent=True) or {})
        if error_validacion:
            return jsonify({'error': error_validacion}), 400
        cursor.execute(
            """
            UPDATE carreras
            SET nombre = %s, ciclo = %s, descripcion = %s, duracion = %s,
                modalidad = %s, certificacion = %s, requisitos = %s,
                perfil_egresado = %s, estado = %s
            WHERE id_carrera = %s
            """,
            (
                carrera['nombre'], carrera['ciclo'], carrera['descripcion'],
                carrera['duracion'], carrera['modalidad'], carrera['certificacion'],
                carrera['requisitos'], carrera['perfil_egresado'],
                carrera['estado'], id_carrera
            )
        )
        guardar_modulos_y_turnos(cursor, id_carrera, carrera['modulos'], carrera['turnos'])
        conn.commit()
        return jsonify({'mensaje': 'Carrera actualizada correctamente.'}), 200
    except mysql.connector.IntegrityError:
        if conn:
            conn.rollback()
        return jsonify({'error': 'No se pudo guardar la carrera por un conflicto con los datos existentes.'}), 409
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        print("ERROR MYSQL EN /api/personal/carreras/<id>:", repr(err), flush=True)
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/api/docentes', methods=['GET'])
def obtener_docentes():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id_docente, nombre, cargo, especialidad, turno
            FROM docentes
            WHERE activo = TRUE
            ORDER BY
                CASE WHEN LOWER(especialidad) = 'director' THEN 0 ELSE 1 END,
                FIELD(turno, 'Mañana', 'Tarde', 'Noche'), nombre
            """
        )
        return jsonify(cursor.fetchall()), 200
    except mysql.connector.Error as err:
        print("ERROR MYSQL EN GET /api/docentes:", repr(err), flush=True)
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/api/personal/docentes', methods=['GET', 'POST'])
def gestionar_docentes():
    error_acceso = validar_acceso_personal()
    if error_acceso:
        return error_acceso

    if request.method == 'POST':
        docente, error_validacion = validar_datos_docente(request.get_json(silent=True) or {})
        if error_validacion:
            return jsonify({'error': error_validacion}), 400
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO docentes (nombre, cargo, especialidad, turno, activo)
                VALUES (%s, %s, %s, %s, TRUE)
                """,
                (docente['nombre'], docente['cargo'], docente['especialidad'], docente['turno'])
            )
            id_docente = cursor.lastrowid
            conn.commit()
            return jsonify({'mensaje': 'Docente agregado correctamente.', 'id_docente': id_docente}), 201
        except mysql.connector.IntegrityError:
            if conn:
                conn.rollback()
            return jsonify({'error': 'Ya existe una persona registrada con ese nombre.'}), 409
        except mysql.connector.Error as err:
            if conn:
                conn.rollback()
            print("ERROR MYSQL EN POST /api/personal/docentes:", repr(err), flush=True)
            return jsonify({'error': f'Error de base de datos: {err}'}), 500
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id_docente, nombre, cargo, especialidad, turno, activo
            FROM docentes
            ORDER BY nombre
            """
        )
        return jsonify(cursor.fetchall()), 200
    except mysql.connector.Error as err:
        print("ERROR MYSQL EN GET /api/personal/docentes:", repr(err), flush=True)
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/api/personal/docentes/<int:id_docente>', methods=['PUT', 'DELETE'])
def gestionar_docente(id_docente):
    error_acceso = validar_acceso_personal()
    if error_acceso:
        return error_acceso

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id_docente FROM docentes WHERE id_docente = %s", (id_docente,))
        if not cursor.fetchone():
            return jsonify({'error': 'No se encontró el docente solicitado.'}), 404

        if request.method == 'DELETE':
            cursor.execute("UPDATE docentes SET activo = FALSE WHERE id_docente = %s", (id_docente,))
            conn.commit()
            return jsonify({'mensaje': 'Docente retirado de la plana pública.'}), 200

        datos = request.get_json(silent=True) or {}
        docente, error_validacion = validar_datos_docente(datos)
        if error_validacion:
            return jsonify({'error': error_validacion}), 400
        activo = datos.get('activo') is True
        cursor.execute(
            """
            UPDATE docentes
            SET nombre = %s, cargo = %s, especialidad = %s, turno = %s, activo = %s
            WHERE id_docente = %s
            """,
            (
                docente['nombre'], docente['cargo'], docente['especialidad'],
                docente['turno'], activo, id_docente
            )
        )
        conn.commit()
        return jsonify({'mensaje': 'Docente actualizado correctamente.'}), 200
    except mysql.connector.IntegrityError:
        if conn:
            conn.rollback()
        return jsonify({'error': 'Ya existe una persona registrada con ese nombre.'}), 409
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        print("ERROR MYSQL EN /api/personal/docentes/<id>:", repr(err), flush=True)
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ---------------------------------------------------------
# SOLICITUD PÚBLICA DE INSCRIPCIÓN (sin crear una cuenta)
# ---------------------------------------------------------
@app.route('/api/solicitudes-inscripcion', methods=['POST'])
def crear_solicitud_inscripcion():
    datos = request.get_json(silent=True) or {}
    nombres = str(datos.get('nombres') or '').strip()
    apellidos = str(datos.get('apellidos') or '').strip()
    correo = str(datos.get('correo') or '').strip().lower()
    telefono = str(datos.get('telefono') or '').strip()
    modulo = str(datos.get('modulo') or '').strip()

    try:
        id_carrera = int(datos.get('id_carrera'))
        id_turno = int(datos.get('id_turno'))
    except (TypeError, ValueError):
        return jsonify({'error': 'Selecciona una especialidad y un turno válidos.'}), 400

    if not nombres or len(nombres) > 100:
        return jsonify({'error': 'Ingresa nombres válidos (máximo 100 caracteres).'}), 400
    if not apellidos or len(apellidos) > 100:
        return jsonify({'error': 'Ingresa apellidos válidos (máximo 100 caracteres).'}), 400
    if len(correo) > 150 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', correo):
        return jsonify({'error': 'Ingresa un correo electrónico válido.'}), 400
    if not re.fullmatch(r'[0-9+()\-\s]{7,20}', telefono) or sum(caracter.isdigit() for caracter in telefono) < 7:
        return jsonify({'error': 'Ingresa un número de celular válido.'}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT nombre_modulo
            FROM modulos_carrera
            WHERE id_carrera = %s
            ORDER BY id_modulo ASC
            """,
            (id_carrera,)
        )
        modulos_disponibles = [fila['nombre_modulo'] for fila in cursor.fetchall()]
        if not modulos_disponibles:
            modulos_disponibles = MODULOS_POR_CARRERA.get(id_carrera, [])
        if modulo not in modulos_disponibles:
            return jsonify({'error': 'Selecciona un módulo válido para la especialidad elegida.'}), 400

        configuracion = obtener_configuracion_publica(cursor)
        hoy = date.today().isoformat()
        fecha_inicio = configuracion['fecha_inicio_matricula']
        fecha_fin = configuracion['fecha_fin_matricula']
        if fecha_inicio and hoy < fecha_inicio:
            return jsonify({'error': f'Las inscripciones abrirán el {fecha_inicio}.'}), 409
        if fecha_fin and hoy > fecha_fin:
            return jsonify({'error': 'El periodo de inscripción ya finalizó.'}), 409

        cursor.execute(
            """
            SELECT s.vacantes
            FROM carreras c
            JOIN secciones_turnos s ON s.id_carrera = c.id_carrera
            WHERE c.id_carrera = %s
              AND s.id_turno = %s
              AND s.activo = TRUE
              AND c.estado = 'publicada'
            """,
            (id_carrera, id_turno)
        )
        turno = cursor.fetchone()
        if not turno:
            return jsonify({'error': 'La especialidad o el turno seleccionado ya no está disponible.'}), 400
        if turno['vacantes'] <= 0:
            return jsonify({'error': 'No quedan vacantes disponibles en ese turno.'}), 409

        codigo = None
        for _ in range(10):
            candidato = f"PRE-{datetime.now().year}-{random.randint(1000, 9999)}"
            try:
                cursor.execute(
                    """
                    INSERT INTO solicitudes_inscripcion
                        (codigo_seguimiento, nombres, apellidos, correo, telefono, id_carrera, id_turno, modulo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (candidato, nombres, apellidos, correo, telefono, id_carrera, id_turno, modulo)
                )
                codigo = candidato
                break
            except mysql.connector.IntegrityError:
                continue

        if not codigo:
            conn.rollback()
            return jsonify({'error': 'No se pudo generar un código de seguimiento. Intenta nuevamente.'}), 500

        conn.commit()
        return jsonify({
            'mensaje': 'Solicitud de inscripción recibida.',
            'codigo_seguimiento': codigo,
            'estado': 'Recibida'
        }), 201

    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/api/solicitudes-inscripcion', methods=['GET'])
def obtener_solicitudes_inscripcion():
    error_acceso = validar_acceso_personal()
    if error_acceso:
        return error_acceso

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT s.codigo_seguimiento, s.nombres, s.apellidos, s.correo, s.telefono,
                   s.id_solicitud, s.modulo, s.estado, s.fecha_solicitud,
                   c.nombre AS carrera, t.nombre_turno AS turno
            FROM solicitudes_inscripcion s
            JOIN carreras c ON c.id_carrera = s.id_carrera
            JOIN secciones_turnos t ON t.id_turno = s.id_turno
            ORDER BY s.fecha_solicitud DESC, s.id_solicitud DESC
            """
        )
        return jsonify(cursor.fetchall()), 200

    except mysql.connector.Error as err:
        print("ERROR MYSQL EN GET /api/solicitudes-inscripcion:", repr(err), flush=True)
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route('/api/solicitudes-inscripcion/<int:id_solicitud>/estado', methods=['PATCH'])
def actualizar_estado_solicitud_inscripcion(id_solicitud):
    error_acceso = validar_acceso_personal()
    if error_acceso:
        return error_acceso

    datos = request.get_json(silent=True) or {}
    nuevo_estado = datos.get('estado')
    if nuevo_estado not in ('Aprobada', 'Rechazada'):
        return jsonify({'error': 'El estado debe ser Aprobada o Rechazada.'}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT estado
            FROM solicitudes_inscripcion
            WHERE id_solicitud = %s
            FOR UPDATE
            """,
            (id_solicitud,)
        )
        solicitud = cursor.fetchone()
        if not solicitud:
            return jsonify({'error': 'No se encontró la solicitud.'}), 404
        if solicitud['estado'] in ('Aprobada', 'Rechazada', 'Cerrada'):
            return jsonify({'error': 'Esta solicitud ya fue resuelta.'}), 409

        cursor.execute(
            """
            UPDATE solicitudes_inscripcion
            SET estado = %s
            WHERE id_solicitud = %s
            """,
            (nuevo_estado, id_solicitud)
        )
        conn.commit()
        return jsonify({'mensaje': f'Solicitud {nuevo_estado.lower()} correctamente.', 'estado': nuevo_estado}), 200
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        print("ERROR MYSQL EN PATCH /api/solicitudes-inscripcion:", repr(err), flush=True)
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ---------------------------------------------------------
# 2. REGISTRO DE ESTUDIANTE (RF-06, RF-07, RNF-03)
# ---------------------------------------------------------
@app.route('/api/registro', methods=['POST'])
def registrar_estudiante():
    datos = request.get_json(silent=True) or {}
    campos_req = ['dni', 'nombres', 'apellidos', 'correo', 'telefono', 'password']

    if not all(str(datos.get(c) or '').strip() for c in campos_req):
        return jsonify({'error': 'Todos los campos son obligatorios'}), 400

    dni = str(datos['dni']).strip()
    correo = str(datos['correo']).strip()
    nombres = str(datos['nombres']).strip()
    apellidos = str(datos['apellidos']).strip()
    telefono = str(datos['telefono']).strip()
    password = str(datos['password'])

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        password_hash = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO usuarios (nombre_usuario, correo, hash_contrasena, rol, estado)
            VALUES (%s, %s, %s, 'estudiante', 'activo')
            """,
            (dni, correo, password_hash)
        )
        id_usuario = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO estudiantes (id_usuario, documento, nombres, apellidos, telefono)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (id_usuario, dni, nombres, apellidos, telefono)
        )

        conn.commit()
        return jsonify({'mensaje': 'Cuenta creada correctamente. Ahora puedes iniciar sesión.'}), 201

    except mysql.connector.IntegrityError:
        if conn:
            conn.rollback()
        return jsonify({'error': 'El DNI o correo electrónico ya se encuentra registrado.'}), 409
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ---------------------------------------------------------
# 3. INICIO DE SESIÓN (RF-07, RNF-01)
# ---------------------------------------------------------
@app.route('/api/login', methods=['POST'])
def login():
    datos = request.get_json(silent=True) or {}
    usuario = (datos.get('usuario') or '').strip()
    password = datos.get('password') or ''

    if not usuario or not password:
        return jsonify({'error': 'Debe ingresar usuario/correo y contraseña.'}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT u.id_usuario, u.nombre_usuario, u.correo, u.hash_contrasena,
                   u.rol, u.estado, e.id_estudiante, e.nombres, e.apellidos, e.documento
            FROM usuarios u
            LEFT JOIN estudiantes e ON u.id_usuario = e.id_usuario
            WHERE u.nombre_usuario = %s OR u.correo = %s
            LIMIT 1
            """,
            (usuario, usuario)
        )
        user = cursor.fetchone()

        if user and check_password_hash(user['hash_contrasena'], password):
            if user['estado'] != 'activo':
                return jsonify({'error': 'El usuario se encuentra inactivo.'}), 403

            del user['hash_contrasena']
            del user['estado']
            return jsonify({'mensaje': 'Acceso exitoso', 'usuario': user}), 200

        return jsonify({'error': 'Credenciales incorrectas'}), 401

    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ---------------------------------------------------------
# 4. ENVIAR SOLICITUD DE AUTOMATRÍCULA (RF-10, RF-12)
# ---------------------------------------------------------
@app.route('/api/matriculas', methods=['POST'])
def crear_matricula():
    datos = request.get_json(silent=True) or {}
    id_estudiante = datos.get('id_estudiante')
    id_carrera = datos.get('id_carrera')
    id_turno = datos.get('id_turno')

    if not all([id_estudiante, id_carrera, id_turno]):
        return jsonify({'error': 'Debe iniciar sesión como estudiante y seleccionar carrera y turno.'}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        conn.autocommit = False
        cursor = conn.cursor(dictionary=True)

        # Verificar que el estudiante exista
        cursor.execute("SELECT id_estudiante FROM estudiantes WHERE id_estudiante = %s", (id_estudiante,))
        if not cursor.fetchone():
            conn.rollback()
            return jsonify({'error': 'El perfil de estudiante no es válido.'}), 404

        # Bloquear la fila del turno para evitar condiciones de carrera
        cursor.execute(
            """
            SELECT vacantes
            FROM secciones_turnos
            WHERE id_turno = %s AND id_carrera = %s AND activo = TRUE
            FOR UPDATE
            """,
            (id_turno, id_carrera)
        )
        turno = cursor.fetchone()
        if not turno:
            conn.rollback()
            return jsonify({'error': 'El turno seleccionado no corresponde a la carrera elegida.'}), 400
        if turno['vacantes'] <= 0:
            conn.rollback()
            return jsonify({'error': 'Lo sentimos, ya no quedan vacantes en este turno.'}), 400

        # Obtener periodo activo
        cursor.execute(
            """
            SELECT id_periodo
            FROM periodos
            WHERE estado = 'activo'
            ORDER BY id_periodo DESC
            LIMIT 1
            """
        )
        periodo = cursor.fetchone()
        if not periodo:
            conn.rollback()
            return jsonify({'error': 'No hay un periodo académico activo en este momento.'}), 400

        # Evitar matrícula duplicada en la misma carrera y periodo
        cursor.execute(
            """
            SELECT id_matricula
            FROM matriculas
            WHERE id_estudiante = %s
              AND id_carrera = %s
              AND id_periodo = %s
              AND estado NOT IN ('Anulada', 'Rechazada')
            LIMIT 1
            """,
            (id_estudiante, id_carrera, periodo['id_periodo'])
        )
        if cursor.fetchone():
            conn.rollback()
            return jsonify({'error': 'Ya tienes una solicitud o matrícula activa para esta carrera en el periodo actual.'}), 409

        # Generar código único de seguimiento
        codigo = None
        for _ in range(10):
            candidato = f"MAT-{datetime.now().year}-{random.randint(1000, 9999)}"
            try:
                cursor.execute(
                    """
                    INSERT INTO matriculas (codigo_seguimiento, id_estudiante, id_carrera, id_turno, id_periodo, estado)
                    VALUES (%s, %s, %s, %s, %s, 'Enviada')
                    """,
                    (candidato, id_estudiante, id_carrera, id_turno, periodo['id_periodo'])
                )
                codigo = candidato
                break
            except mysql.connector.IntegrityError:
                continue

        if not codigo:
            conn.rollback()
            return jsonify({'error': 'No se pudo generar un código de seguimiento único, intente de nuevo.'}), 500

        # Descontar 1 vacante de forma segura
        cursor.execute(
            """
            UPDATE secciones_turnos
            SET vacantes = vacantes - 1
            WHERE id_turno = %s AND id_carrera = %s AND activo = TRUE AND vacantes > 0
            """,
            (id_turno, id_carrera)
        )
        if cursor.rowcount != 1:
            conn.rollback()
            return jsonify({'error': 'El turno o sus vacantes ya no están disponibles.'}), 409

        conn.commit()
        return jsonify({
            'mensaje': 'Solicitud de automatrícula enviada con éxito.',
            'codigo_seguimiento': codigo,
            'estado': 'Enviada'
        }), 201

    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


# ---------------------------------------------------------
# 5. CONSULTAR MIS SOLICITUDES (RF-13)
# ---------------------------------------------------------
@app.route('/api/matriculas/<int:id_estudiante>', methods=['GET'])
def mis_matriculas(id_estudiante):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT m.codigo_seguimiento, m.estado, m.observacion, m.fecha_solicitud,
                   c.nombre AS carrera, t.nombre_turno AS turno, p.nombre AS periodo
            FROM matriculas m
            JOIN carreras c ON m.id_carrera = c.id_carrera
            JOIN secciones_turnos t ON m.id_turno = t.id_turno
            JOIN periodos p ON m.id_periodo = p.id_periodo
            WHERE m.id_estudiante = %s
            ORDER BY m.fecha_solicitud DESC
            """,    
            (id_estudiante,)
        )

        lista = cursor.fetchall()
        return jsonify(lista), 200

    except mysql.connector.Error as err:
        return jsonify({'error': f'Error de base de datos: {err}'}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(host='0.0.0.0', debug=debug_mode, port=port)