# 🚀 Guía Rápida de Inicio

## 1️⃣ Requisitos Previos Instalados
- Python 3.9+
- PostgreSQL ejecutándose
- Redis ejecutándose

## 2️⃣ Configuración Rápida (5 minutos)

```bash
# Copiar configuración
copy .env.example .env

# Editar .env con tus valores
# DATABASE_URL=postgresql://user:password@localhost:5432/python_flash_db
# REDIS_URL=redis://localhost:6379/0

# Crear entorno virtual
python -m venv venv
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Inicializar BD
python seed_db.py

# Iniciar servidor
python -m uvicorn main:app --reload
```

## 3️⃣ Probar API

**1. Abre en navegador:**
```
http://localhost:8000/docs
```

**2. O usa curl:**
```bash
# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"admin@example.com\", \"password\": \"admin123456\"}"

# Obtener token (copia el access_token)

# Usar token
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 4️⃣ Credenciales de Prueba

| Usuario | Email | Contraseña | Rol |
|---------|-------|------------|-----|
| Admin | admin@example.com | admin123456 | Admin |
| User | user@example.com | user123456 | User |

## 5️⃣ Próximos Pasos

1. Crear nuevos usuarios y roles en `/docs`
2. Asignar permisos a roles
3. Asignar roles a usuarios
4. Revisar logs en `logs/app.log`
5. Ver auditoría en tabla `audit_logs` (BD)

## 📚 Documentación Completa

Ver [README.md](README.md) para documentación detallada
