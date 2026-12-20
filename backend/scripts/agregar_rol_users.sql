-- Si el logín falla puede ser causa de falta de rol, para lo siguiente se debe agregar un rol a la tabla de usuarios 


--   "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U health_app -d health_tracker -f scripts/migrar_autenticacion.sql´
CREATE TYPE user_role AS ENUM ('user', 'pro');
ADD COLUMN role user_role NOT NULL DEFAULT 'user';