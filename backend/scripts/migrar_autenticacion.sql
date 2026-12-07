-- Actualiza una base de datos creada ANTES de que existiera la autenticación.
--
-- Ahora los medicamentos, las citas y el perfil pertenecen a un usuario
-- (columna user_id). La API crea las tablas que faltan, pero no modifica las
-- que ya existen, así que hay que borrar las antiguas para que las cree de
-- nuevo con la estructura actual.
--
-- ATENCIÓN: borra todos los datos guardados en la base de desarrollo
-- (medicamentos, horarios, citas, recordatorios, tomas y perfil). Esos datos
-- no tenían dueño, por eso no se pueden conservar.
--
-- Ejecutar UNA sola vez, con la API apagada (pide la contraseña health_app):
--   "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U health_app -d health_tracker -f scripts/migrar_autenticacion.sql
-- Luego encender la API: crea las tablas nuevas al arrancar.
-- Quien instala el proyecto desde cero NO necesita este script.

DROP TABLE IF EXISTS intake_logs, reminders, schedules, medications, appointments, user_profile CASCADE;
