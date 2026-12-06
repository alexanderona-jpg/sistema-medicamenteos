-- Crea el usuario y la base de datos de desarrollo de Health Tracker.
-- Ejecutar UNA sola vez con el superusuario de PostgreSQL:
--   "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -f scripts/crear_bd.sql
-- (pedirá la contraseña que pusiste al instalar PostgreSQL).
-- Las tablas NO se crean aquí: la API las crea sola al arrancar.

CREATE ROLE health_app WITH LOGIN PASSWORD 'health_app';
CREATE DATABASE health_tracker OWNER health_app;
-- Base aparte para las pruebas automáticas (se borra y recrea en cada corrida).
CREATE DATABASE health_tracker_test OWNER health_app;
