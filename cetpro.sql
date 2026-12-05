CREATE DATABASE IF NOT EXISTS cetpro_maynas CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE cetpro_maynas;

-- 1. Tabla de usuarios (RF-06, RF-07, RNF-03)
CREATE TABLE usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario VARCHAR(50) NOT NULL UNIQUE,
    correo VARCHAR(100) NOT NULL UNIQUE,
    hash_contrasena VARCHAR(255) NOT NULL,
    rol ENUM('estudiante', 'apoderado', 'docente', 'administrativo', 'admin') DEFAULT 'estudiante',
    estado ENUM('activo', 'inactivo') DEFAULT 'activo',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Tabla de estudiantes
CREATE TABLE estudiantes (
    id_estudiante INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    documento VARCHAR(15) NOT NULL UNIQUE,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    telefono VARCHAR(20),
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
);

-- 3. Tabla de carreras / programas de estudios (RF-02, RF-03)
CREATE TABLE carreras (
    id_carrera INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    ciclo ENUM('TECNICO', 'AUXILIAR TECNICO') NOT NULL,
    descripcion TEXT NOT NULL,
    duracion VARCHAR(50) NOT NULL,
    requisitos TEXT NOT NULL,
    perfil_egresado TEXT NOT NULL,
    estado ENUM('publicada', 'inactiva') DEFAULT 'publicada'
);

-- 4. Tabla de periodos académicos (RF-09)
CREATE TABLE periodos (
    id_periodo INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    estado ENUM('activo', 'cerrado') DEFAULT 'activo'
);

-- 5. Tabla de turnos y vacantes (RF-09)
CREATE TABLE secciones_turnos (
    id_turno INT AUTO_INCREMENT PRIMARY KEY,
    id_carrera INT NOT NULL,
    nombre_turno ENUM('Mañana (7:30 - 12:30)', 'Tarde (14:00 - 18:30)', 'Noche (18:30 - 21:30)') NOT NULL,
    vacantes INT NOT NULL DEFAULT 25,
    FOREIGN KEY (id_carrera) REFERENCES carreras(id_carrera) ON DELETE CASCADE
);

-- Solicitudes públicas previas a la creación de una cuenta
CREATE TABLE solicitudes_inscripcion (
    id_solicitud INT AUTO_INCREMENT PRIMARY KEY,
    codigo_seguimiento VARCHAR(20) NOT NULL UNIQUE,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    correo VARCHAR(150) NOT NULL,
    telefono VARCHAR(20) NOT NULL,
    id_carrera INT NOT NULL,
    id_turno INT NOT NULL,
    estado ENUM('Recibida', 'En revisión', 'Observada', 'Aprobada', 'Rechazada') DEFAULT 'Recibida',
    fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_carrera) REFERENCES carreras(id_carrera),
    FOREIGN KEY (id_turno) REFERENCES secciones_turnos(id_turno)
);

-- 6. Tabla de matrículas (RF-10, RF-12, RF-13)
CREATE TABLE matriculas (
    id_matricula INT AUTO_INCREMENT PRIMARY KEY,
    codigo_seguimiento VARCHAR(20) NOT NULL UNIQUE,
    id_estudiante INT NOT NULL,
    id_carrera INT NOT NULL,
    id_turno INT NOT NULL,
    id_periodo INT NOT NULL,
    estado ENUM('Enviada', 'En revisión', 'Observada', 'Aprobada', 'Rechazada') DEFAULT 'Enviada',
    observacion TEXT NULL,
    fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_estudiante) REFERENCES estudiantes(id_estudiante),
    FOREIGN KEY (id_carrera) REFERENCES carreras(id_carrera),
    FOREIGN KEY (id_turno) REFERENCES secciones_turnos(id_turno),
    FOREIGN KEY (id_periodo) REFERENCES periodos(id_periodo)
);

-- ==========================================================
-- DATOS INICIALES (Iquitos - Loreto)
-- ==========================================================
INSERT INTO periodos (nombre, fecha_inicio, fecha_fin, estado) 
VALUES ('2026-II', '2026-08-01', '2026-12-20', 'activo');

INSERT INTO carreras (nombre, ciclo, descripcion, duracion, requisitos, perfil_egresado) VALUES
('Plataformas y Servicios de TI - 1', 'TECNICO', 'Formación práctica en soporte técnico, ofimática empresarial, redes locales y desarrollo web.', '2 años (4 módulos)', 'Copia de DNI, Certificado de estudios, 2 fotos tamaño carné.', 'Capaz de dar soporte TI y administrar sistemas informáticos en empresas de Loreto.'),
('Cocina y Servicios Gastronómicos 2', 'TECNICO', 'Preparación de platos regionales, nacionales e internacionales y gestión de servicios gastronómicos.', '2 años (4 módulos)', 'Copia de DNI, Certificado de estudios, Carnet de sanidad.', 'Especialista en elaboración de alimentos y atención en establecimientos gastronómicos.'),
('Estilismo', 'TECNICO', 'Técnicas modernas de corte, colorimetría, tratamiento capilar, manicura y maquillaje profesional.', '2 años (4 módulos)', 'Copia de DNI, Ficha de inscripción, Materiales básicos de práctica.', 'Especialista capacitado para gestionar su propio salón de belleza o spa.'),
('Fabricación de Prendas de Vestir', 'TECNICO', 'Patronaje industrial, corte y confección de prendas de vestir deportivas, casuales y uniformes.', '2 años (2 módulos)', 'Copia de DNI, Certificado de estudios, Kits de costura básica.', 'Operario y diseñador de prendas con acabado industrial.'),
('Soldadura', 'TECNICO', 'Procesos de soldadura eléctrica, MIG/MAG y corte de estructuras metálicas con normas de seguridad.', '2 años (4 módulos)', 'Copia de DNI, Certificado de estudios, Equipo de protección personal básico.', 'Técnico soldador capacitado para trabajos en metalmecánica y estructuras.'),
('Mantenimiento de Motos y Vehículos Afines', 'TECNICO', 'Diagnóstico, mantenimiento preventivo y reparación de motores y sistemas eléctricos de vehículos menores.', '2 años (4 módulos)', 'Copia de DNI, Seguro contra accidentes o declaración jurada.', 'Técnico especialista en mantenimiento integral de motocicletas y vehículos afines.'),
('Panificación Industrial - 3', 'TECNICO', 'Elaboración a escala de panes, pastelería, bollería y control de calidad en plantas panificadoras.', '2 años (4 módulos)', 'Copia de DNI, Certificado de estudios, Carnet de sanidad.', 'Técnico en producción de panadería y pastelería con estándares sanitarios.'),
('Mantenimiento de Servicios Eléctricos', 'TECNICO', 'Instalaciones eléctricas residenciales y comerciales, tableros, iluminación y mantenimiento preventivo.', '2 años (4 módulos)', 'Copia de DNI, Certificado de estudios, Herramientas básicas.', 'Técnico electricista capaz de instalar y mantener sistemas eléctricos seguros.'),
('Asistencia en Contabilidad', 'AUXILIAR TECNICO', 'Registro de operaciones contables, documentos comerciales, libros básicos y apoyo administrativo contable.', '1 año (2 módulos)', 'Copia de DNI, Certificado de estudios, 2 fotos tamaño carné.', 'Asistente apto para apoyar en procesos contables y documentarios en empresas.'),
('Apoyo Administrativo', 'AUXILIAR TECNICO', 'Gestión documentaria, atención al usuario, archivo, redacción administrativa y herramientas de oficina.', '1 año (2 módulos)', 'Copia de DNI, Certificado de estudios, 2 fotos tamaño carné.', 'Auxiliar capacitado para labores administrativas y de oficina en entidades públicas o privadas.'),
('Operaciones de Almacenamiento', 'AUXILIAR TECNICO', 'Recepción, codificación, control de inventarios, despacho y seguridad en almacenes.', '1 año (2 módulos)', 'Copia de DNI, Certificado de estudios, 2 fotos tamaño carné.', 'Auxiliar operativo para la gestión y control de almacenes e inventarios.'),
('Confección de Artículos de Cuero y Marroquinería', 'AUXILIAR TECNICO', 'Diseño, corte, aparado y costura de bolsos, carteras, correas y artículos de cuero o afines.', '1 año (2 módulos)', 'Copia de DNI, Certificado de estudios, Materiales básicos.', 'Auxiliar capaz de elaborar artículos de marroquinería con acabados de calidad.'),
('Servicios para Recepción de Hostelería', 'AUXILIAR TECNICO', 'Atención al huésped, reservas, registro de ingreso/salida, información turística y protocolos de servicio.', '1 año (2 módulos)', 'Copia de DNI, Certificado de estudios, Buena actitud de servicio.', 'Auxiliar de recepción preparado para atender en hoteles, hospedajes y centros turísticos.');

-- Turnos por programa (id_carrera del 1 al 13 según el orden anterior)
INSERT INTO secciones_turnos (id_carrera, nombre_turno, vacantes) VALUES
-- 1. Plataformas y Servicios de TI - 1 (Mañana - Tarde - Noche)
(1, 'Mañana (7:30 - 12:30)', 25),
(1, 'Tarde (14:00 - 18:30)', 25),
(1, 'Noche (18:30 - 21:30)', 25),
-- 2. Cocina y Servicios Gastronómicos 2 (Mañana - Tarde - Noche)
(2, 'Mañana (7:30 - 12:30)', 25),
(2, 'Tarde (14:00 - 18:30)', 25),
(2, 'Noche (18:30 - 21:30)', 25),
-- 3. Estilismo (Mañana y Noche)
(3, 'Mañana (7:30 - 12:30)', 25),
(3, 'Noche (18:30 - 21:30)', 25),
-- 4. Fabricación de Prendas de Vestir (Mañana y Noche)
(4, 'Mañana (7:30 - 12:30)', 25),
(4, 'Noche (18:30 - 21:30)', 25),
-- 5. Soldadura (Noche)
(5, 'Noche (18:30 - 21:30)', 25),
-- 6. Mantenimiento de Motos y Vehículos Afines (Mañana y Noche)
(6, 'Mañana (7:30 - 12:30)', 25),
(6, 'Noche (18:30 - 21:30)', 25),
-- 7. Panificación Industrial - 3 (Mañana y Noche)
(7, 'Mañana (7:30 - 12:30)', 25),
(7, 'Noche (18:30 - 21:30)', 25),
-- 8. Mantenimiento de Servicios Eléctricos (Noche)
(8, 'Noche (18:30 - 21:30)', 25),
-- 9. Asistencia en Contabilidad (Mañana y Noche)
(9, 'Mañana (7:30 - 12:30)', 25),
(9, 'Noche (18:30 - 21:30)', 25),
-- 10. Apoyo Administrativo (Mañana - Tarde - Noche)
(10, 'Mañana (7:30 - 12:30)', 25),
(10, 'Tarde (14:00 - 18:30)', 25),
(10, 'Noche (18:30 - 21:30)', 25),
-- 11. Operaciones de Almacenamiento: sin turno en la tabla original
-- 12. Confección de Artículos de Cuero y Marroquinería (Noche)
(12, 'Noche (18:30 - 21:30)', 25),
-- 13. Servicios para Recepción de Hostelería (Noche)
(13, 'Noche (18:30 - 21:30)', 25);
