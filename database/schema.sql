--PRIMER SQL DE PRUEBA (IGNORAR)

-- Eliminamos tablas si existen (para pruebas)
DROP TABLE IF EXISTS empleados;
DROP TABLE IF EXISTS departamentos;

-- Tabla de departamentos
CREATE TABLE departamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL
);

-- Tabla de empleados
CREATE TABLE empleados (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    puesto TEXT NOT NULL,
    salario REAL,
    departamento_id INTEGER,
    FOREIGN KEY (departamento_id) REFERENCES departamentos(id)
);

-- Datos iniciales
INSERT INTO departamentos (nombre) VALUES
('Recursos Humanos'),
('Finanzas'),
('TI'),
('Ventas');

INSERT INTO empleados (nombre, puesto, salario, departamento_id) VALUES
('Ana Pérez', 'Gerente de RRHH', 8500, 1),
('Luis Gómez', 'Contador', 7200, 2),
('María Díaz', 'Desarrolladora', 9500, 3),
('Carlos Soto', 'Vendedor', 6000, 4),
('Elena López', 'Analista de sistemas', 8800, 3);

