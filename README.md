# PythonFastAPI API - Gestión de Roles y Usuarios con RBAC

<div align="center">

**API Profesional con FastAPI para Gestión de Roles y Usuarios**

[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

## 📋 Tabla de Contenidos

- [Características](#características)
- [Requisitos Previos](#requisitos-previos)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Uso](#uso)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [API Endpoints](#api-endpoints)
- [Base de Datos](#base-de-datos)
- [Seguridad](#seguridad)
- [Caché y Rendimiento](#caché-y-rendimiento)
- [Logging y Auditoría](#logging-y-auditoría)
- [Notificaciones](#notificaciones)
- [Mejores Prácticas](#mejores-prácticas)
- [Troubleshooting](#troubleshooting)

---

## 🚀 Características

### Gestión de Roles
- ✅ Crear, editar, eliminar y visualizar roles
- ✅ Asignar múltiples permisos a cada rol
- ✅ Roles activos/inactivos
- ✅ Auditoría completa de cambios (quién, cuándo, qué)

### Gestión de Usuarios
- ✅ Crear, editar, eliminar y visualizar usuarios
- ✅ Asignar múltiples roles a cada usuario
- ✅ Usuarios activos/inactivos
- ✅ Control de acceso basado en roles (RBAC)
- ✅ Auditoría completa de cambios

### Seguridad
- ✅ Autenticación con JWT (JSON Web Tokens)
- ✅ Hashing de contraseñas con bcrypt
- ✅ Tokens de acceso y refresh
- ✅ Protección contra ataques comunes
- ✅ CORS configurado

### Rendimiento
- ✅ Caché Redis para consultas frecuentes
- ✅ Queries optimizadas con lazy loading
- ✅ Paginación en listados
- ✅ Índices en base de datos

### Logging y Auditoría
- ✅ Logging estructurado a archivos y consola
- ✅ Trail de auditoría completo
- ✅ Rotación de logs
- ✅ Niveles configurables

### Notificaciones
- ✅ Sistema de notificaciones por email
- ✅ Templates HTML profesionales
- ✅ Notificaciones asincrónicas (no bloqueantes)

### Código Limpio
- ✅ Principios SOLID
- ✅ Arquitectura en capas
- ✅ Código bien documentado
- ✅ Type hints en todo el código
- ✅ Validación con Pydantic

---

## 📦 Requisitos Previos

Antes de comenzar, asegúrate de tener instalado:

1. **Python 3.9+**
   ```bash
   python --version
   ```

2. **PostgreSQL 12+**
   - [Descargar PostgreSQL](https://www.postgresql.org/download/)
   - Crear una base de datos para la aplicación

3. **Redis**
   - [Descargar Redis](https://redis.io/download/)
   - O usar Docker: `docker run -d -p 6379:6379 redis:latest`

4. **Git** (opcional, para clonar el repositorio)

### Sistema Operativo Compatible
- Windows 10+
- macOS 10.14+
- Linux (Ubuntu 18.04+, CentOS 7+, etc.)

---

## 🔧 Instalación

### Paso 1: Clonar o Descargar el Proyecto

```bash
# Si tienes git instalado
git clone <repository-url>
cd PythonFastAPI

# O simplemente descargar y extraer el archivo ZIP
```

### Paso 2: Crear Entorno Virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

**Descripción de Dependencias:**

| Paquete | Versión | Propósito |
|---------|---------|----------|
| FastAPI | 0.104.1 | Framework web asincrónico |
| uvicorn | 0.24.0 | Servidor ASGI |
| SQLAlchemy | 2.0.23 | ORM para base de datos |
| psycopg2 | 2.9.9 | Driver PostgreSQL |
| pydantic | 2.5.0 | Validación de datos |
| python-jose | 3.3.0 | Manejo de JWT |
| passlib | 1.7.4 | Hashing de contraseñas |
| redis | 5.0.1 | Cliente Redis |
| python-dotenv | 1.0.0 | Gestión de variables de entorno |

---

## ⚙️ Configuración

### Paso 1: Configurar Base de Datos

1. **Crear base de datos en PostgreSQL:**

```sql
-- Conectar a PostgreSQL
psql -U postgres

-- Crear base de datos
CREATE DATABASE python_flash_db;

-- Crear usuario (opcional, pero recomendado)
CREATE USER flask_user WITH PASSWORD 'secure_password_here';
GRANT ALL PRIVILEGES ON DATABASE python_flash_db TO flask_user;

-- Salir
\q
```

### Paso 2: Crear Archivo .env

Copiar el archivo `.env.example` a `.env`:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Editar `.env` con tus valores:

```env
# Database Configuration
DATABASE_URL=postgresql://flask_user:secure_password_here@localhost:5432/python_flash_db

# JWT Configuration
SECRET_KEY=your-super-secret-key-change-in-production-use-openssl-rand-hex-32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Application Configuration
APP_NAME=PythonFastAPI API
APP_VERSION=1.0.0
DEBUG=False
ENVIRONMENT=production

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# CORS Configuration
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:8000", "http://localhost:8080"]

# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@PythonFastAPI.com
```

**Generar SECRET_KEY seguro:**

```bash
# En Python
python -c "import secrets; print(secrets.token_hex(32))"

# O en línea de comando (Linux/macOS)
openssl rand -hex 32
```

### Paso 3: Verificar Conexión a Redis

```bash
# Probar conexión a Redis
redis-cli ping

# Debería devolver: PONG
```

**Si usas Docker para Redis:**

```bash
docker run -d -p 6379:6379 --name python_flash_redis redis:latest
docker exec python_flash_redis redis-cli ping
```

---

## 🚀 Uso

### Paso 1: Inicializar Base de Datos

```bash
# Crear tablas y datos iniciales
python seed_db.py
```

**Salida esperada:**
```
Database tables created
Created 12 permissions
Created 2 roles: Admin and User
Created 2 test users:
  - admin@example.com / admin123456 (Admin role)
  - user@example.com / user123456 (User role)
Database seeding completed successfully!
```

### Paso 2: Iniciar la Aplicación

```bash
# Modo desarrollo (con auto-reload)
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Modo producción
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

**Salida esperada:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete
```

### Paso 3: Acceder a la API

- **API Documentation (Swagger):** http://localhost:8000/docs
- **Alternative Docs (ReDoc):** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health
- **OpenAPI Schema:** http://localhost:8000/openapi.json

### Paso 4: Probar Endpoints

#### 1. Login y Obtener Token

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"admin@example.com\",
    \"password\": \"admin123456\"
  }"
```

**Respuesta:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### 2. Usar Token para Acceder a Endpoints Protegidos

```bash
# Reemplazar YOUR_ACCESS_TOKEN con el token obtenido
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### 3. Listar Usuarios

```bash
curl -X GET "http://localhost:8000/api/v1/users?skip=0&limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### 4. Crear Nuevo Rol

```bash
curl -X POST "http://localhost:8000/api/v1/roles" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Editor\",
    \"description\": \"Editor rol with edit permissions\",
    \"permission_ids\": []
  }"
```

#### 5. Crear Nuevo Usuario

```bash
curl -X POST "http://localhost:8000/api/v1/users" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"newuser@example.com\",
    \"username\": \"newuser\",
    \"full_name\": \"New User\",
    \"password\": \"securepassword123\",
    \"role_ids\": []
  }"
```

---

## 📁 Estructura del Proyecto

```
PythonFastAPI/
│
├── app/                              # Aplicación principal
│   ├── __init__.py
│   ├── api/                          # API endpoints
│   │   ├── __init__.py
│   │   └── endpoints/
│   │       ├── __init__.py
│   │       ├── auth.py              # Endpoints de autenticación
│   │       ├── roles.py             # Endpoints de roles
│   │       ├── users.py             # Endpoints de usuarios
│   │       └── permissions.py       # Endpoints de permisos
│   │
│   ├── core/                         # Configuración central
│   │   ├── __init__.py
│   │   ├── config.py                # Configuración y variables de entorno
│   │   ├── database.py              # Conexión a BD
│   │   ├── logger.py                # Sistema de logging
│   │   └── security.py              # JWT y hashing de contraseñas
│   │
│   ├── models/                       # Modelos de BD (SQLAlchemy)
│   │   ├── __init__.py
│   │   ├── user.py                  # Modelo Usuario
│   │   ├── role.py                  # Modelo Rol
│   │   ├── permission.py            # Modelo Permiso
│   │   └── audit_log.py             # Modelo Auditoría
│   │
│   ├── schemas/                      # Esquemas Pydantic (validación)
│   │   ├── __init__.py
│   │   ├── user.py                  # Esquemas de Usuario
│   │   ├── role.py                  # Esquemas de Rol
│   │   ├── permission.py            # Esquemas de Permiso
│   │   └── auth.py                  # Esquemas de Autenticación
│   │
│   ├── services/                     # Lógica de negocio
│   │   ├── __init__.py
│   │   ├── user_service.py          # Servicio de Usuarios
│   │   ├── role_service.py          # Servicio de Roles
│   │   ├── permission_service.py    # Servicio de Permisos
│   │   └── auth_service.py          # Servicio de Autenticación
│   │
│   ├── cache/                        # Sistema de caché
│   │   ├── __init__.py
│   │   └── redis.py                 # Servicio Redis
│   │
│   ├── notifications/                # Sistema de notificaciones
│   │   ├── __init__.py
│   │   └── email.py                 # Servicio de Email
│   │
│   ├── middleware/                   # Middlewares personalizados
│   │   └── __init__.py
│   │
│   ├── utils/                        # Funciones utilitarias
│   │   └── __init__.py
│   │
│   └── logs/                         # Archivos de log (generado)
│       └── app.log
│
├── main.py                           # Punto de entrada de la aplicación
├── seed_db.py                        # Script para inicializar BD
├── test_api.py                       # Script de pruebas rápidas
├── requirements.txt                  # Dependencias Python
├── .env.example                      # Ejemplo de variables de entorno
├── .gitignore                        # Archivos a ignorar en Git
└── README.md                         # Este archivo
```

---

## 🔌 API Endpoints

### Autenticación

| Método | Endpoint | Descripción | Requiere Auth |
|--------|----------|-------------|---|
| POST | `/api/v1/auth/login` | Login y obtener tokens | ❌ |
| POST | `/api/v1/auth/refresh` | Refrescar access token | ❌ |

### Usuarios

| Método | Endpoint | Descripción | Requiere Auth |
|--------|----------|-------------|---|
| GET | `/api/v1/users` | Listar todos los usuarios | ✅ |
| POST | `/api/v1/users` | Crear nuevo usuario | ✅ |
| GET | `/api/v1/users/me` | Obtener usuario actual | ✅ |
| GET | `/api/v1/users/{user_id}` | Obtener usuario por ID | ✅ |
| PUT | `/api/v1/users/{user_id}` | Actualizar usuario | ✅ |
| DELETE | `/api/v1/users/{user_id}` | Eliminar usuario | ✅ |

### Roles

| Método | Endpoint | Descripción | Requiere Auth |
|--------|----------|-------------|---|
| GET | `/api/v1/roles` | Listar todos los roles | ✅ |
| POST | `/api/v1/roles` | Crear nuevo rol | ✅ |
| GET | `/api/v1/roles/{role_id}` | Obtener rol por ID | ✅ |
| PUT | `/api/v1/roles/{role_id}` | Actualizar rol | ✅ |
| DELETE | `/api/v1/roles/{role_id}` | Eliminar rol | ✅ |

### Permisos

| Método | Endpoint | Descripción | Requiere Auth |
|--------|----------|-------------|---|
| GET | `/api/v1/permissions` | Listar todos los permisos | ✅ |
| POST | `/api/v1/permissions` | Crear nuevo permiso | ✅ |
| GET | `/api/v1/permissions/{permission_id}` | Obtener permiso por ID | ✅ |
| PUT | `/api/v1/permissions/{permission_id}` | Actualizar permiso | ✅ |
| DELETE | `/api/v1/permissions/{permission_id}` | Eliminar permiso | ✅ |

### Utilidad

| Método | Endpoint | Descripción | Requiere Auth |
|--------|----------|-------------|---|
| GET | `/health` | Health check | ❌ |
| GET | `/` | Información de API | ❌ |

---

## 🗄️ Base de Datos

### Diagrama de Entidades (ER)

```
┌─────────────────┐
│     Users       │
├─────────────────┤
│ id (UUID) [PK]  │
│ email           │
│ username        │
│ full_name       │
│ password_hash   │
│ is_active       │
│ created_by_id   │
│ created_at      │
│ updated_by_id   │
│ updated_at      │
│ deleted_by_id   │
│ deleted_at      │
└────────┬────────┘
         │
         │ * (many-to-many)
         │
 ┌───────┴───────┐
 │               │
 │  user_roles   │
 │  (join table) │
 │               │
 └───────┬───────┘
         │
         │ * (many-to-many)
         │
┌────────┴────────┐
│     Roles       │
├─────────────────┤
│ id (UUID) [PK]  │
│ name            │
│ description     │
│ is_active       │
│ created_by_id   │
│ created_at      │
│ updated_by_id   │
│ updated_at      │
│ deleted_by_id   │
│ deleted_at      │
└────────┬────────┘
         │
         │ * (many-to-many)
         │
 ┌───────┴───────────┐
 │                   │
 │ role_permissions  │
 │ (join table)      │
 │                   │
 └───────┬───────────┘
         │
         │ * (many-to-many)
         │
┌────────┴──────────────┐
│    Permissions       │
├──────────────────────┤
│ id (UUID) [PK]       │
│ name                 │
│ code                 │
│ description          │
│ is_active            │
│ created_at           │
└──────────────────────┘


┌──────────────────────┐
│    Audit Logs        │
├──────────────────────┤
│ id (UUID) [PK]       │
│ user_id (FK)         │
│ action               │
│ entity_type          │
│ entity_id            │
│ old_values           │
│ new_values           │
│ description          │
│ ip_address           │
│ user_agent           │
│ created_at           │
└──────────────────────┘
```

### Tablas Principales

#### 1. **users** - Tabla de Usuarios
Almacena información de usuarios del sistema.

```sql
CREATE TABLE users (
  id UUID PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  username VARCHAR(100) UNIQUE NOT NULL,
  full_name VARCHAR(255) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  is_active BOOLEAN DEFAULT true,
  last_login TIMESTAMP NULL,
  created_by_id UUID NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_by_id UUID NULL,
  updated_at TIMESTAMP NULL,
  deleted_by_id UUID NULL,
  deleted_at TIMESTAMP NULL
);
```

#### 2. **roles** - Tabla de Roles
Almacena definiciones de roles.

```sql
CREATE TABLE roles (
  id UUID PRIMARY KEY,
  name VARCHAR(100) UNIQUE NOT NULL,
  description TEXT,
  is_active BOOLEAN DEFAULT true,
  created_by_id UUID NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_by_id UUID NULL,
  updated_at TIMESTAMP NULL,
  deleted_by_id UUID NULL,
  deleted_at TIMESTAMP NULL
);
```

#### 3. **permissions** - Tabla de Permisos
Almacena permisos granulares.

```sql
CREATE TABLE permissions (
  id UUID PRIMARY KEY,
  name VARCHAR(100) UNIQUE NOT NULL,
  code VARCHAR(100) UNIQUE NOT NULL,
  description TEXT,
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 4. **user_roles** - Tabla de Relación Usuario-Rol
Relación many-to-many entre usuarios y roles.

```sql
CREATE TABLE user_roles (
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role_id UUID NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
  PRIMARY KEY (user_id, role_id)
);
```

#### 5. **role_permissions** - Tabla de Relación Rol-Permiso
Relación many-to-many entre roles y permisos.

```sql
CREATE TABLE role_permissions (
  role_id UUID NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
  permission_id UUID NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
  PRIMARY KEY (role_id, permission_id)
);
```

#### 6. **audit_logs** - Tabla de Auditoría
Registra todos los cambios en el sistema.

```sql
CREATE TABLE audit_logs (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL,
  action VARCHAR(50) NOT NULL,
  entity_type VARCHAR(50) NOT NULL,
  entity_id UUID NOT NULL,
  old_values TEXT,
  new_values TEXT,
  description TEXT,
  ip_address VARCHAR(45),
  user_agent VARCHAR(500),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🔐 Seguridad

### Autenticación JWT

La API utiliza JSON Web Tokens (JWT) para autenticación:

**Flujo de Autenticación:**

```
1. Usuario envía email + password a /auth/login
2. Servidor verifica credenciales
3. Servidor genera:
   - Access Token (válido 30 minutos)
   - Refresh Token (válido 7 días)
4. Cliente envía Access Token en header Authorization
5. Servidor verifica token antes de procesar solicitud
```

**Estructura del Token JWT:**

```
Header: {
  "alg": "HS256",
  "typ": "JWT"
}

Payload: {
  "sub": "user-id",
  "email": "user@example.com",
  "exp": 1234567890,
  "type": "access"
}

Signature: base64UrlEncode(header) + "." + 
           base64UrlEncode(payload) + "." + 
           signed(header.payload, secret)
```

### Hashing de Contraseñas

Las contraseñas se hashean con **bcrypt** con 12 rondas:

```python
# Crear hash de contraseña
hash = SecurityService.hash_password("mi_contraseña")

# Verificar contraseña
is_valid = SecurityService.verify_password("mi_contraseña", hash)
```

### Mejores Prácticas de Seguridad Implementadas

1. **Never Store Plain Text Passwords** ✅
   - Todas las contraseñas se hashean con bcrypt

2. **Token Expiration** ✅
   - Access tokens expiran en 30 minutos
   - Refresh tokens expiran en 7 días

3. **CORS Protection** ✅
   - Configurado en settings
   - Solo orígenes permitidos pueden acceder

4. **Input Validation** ✅
   - Pydantic valida todos los inputs
   - Validaciones de email, contraseña, etc.

5. **Audit Trail** ✅
   - Todos los cambios se registran
   - Quién, qué, cuándo, dónde

6. **HTTP Headers Security** ✅
   - Headers de seguridad apropiados
   - Protección contra XSS, CSRF, etc.

7. **Rate Limiting** (Recomendado agregar)
   - Usar `slowapi` para limitar requests

---

## ⚡ Caché y Rendimiento

### Redis Caché

El sistema implementa Redis para cachear datos frecuentemente accedidos:

**Estrategia de Caché:**

```python
# Cuando se obtiene un usuario por ID:
cache_key = f"users:{user_id}"

# 1. Verificar en caché
cached_user = await cache.get(cache_key)
if cached_user: return cached_user

# 2. Si no está en caché, obtener de BD
user = db.query(User).get(user_id)

# 3. Guardar en caché (TTL de 1 hora)
await cache.set(cache_key, user, ttl=3600)
```

**Invalidación de Caché:**

Cuando se actualiza un usuario, se invalidan sus entradas de caché:

```python
# Al actualizar usuario:
await cache.delete(f"users:{user_id}")  # Usuario específico
await cache.delete(f"users:all")         # Lista de usuarios
```

**TTL (Time To Live) de Caché:**

| Recurso | TTL | Razón |
|---------|-----|-------|
| Usuarios | 1 hora | Datos que cambian poco |
| Roles | 1 hora | Datos estables |
| Permisos | 1 hora | Datos muy estables |
| Sesiones | 1 hora | Igual que JWT |

### Optimizaciones de Base de Datos

1. **Índices en Columnas Frecuentes**
```sql
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_roles_name ON roles(name);
CREATE INDEX idx_permissions_code ON permissions(code);
```

2. **Lazy Loading y Eager Loading**
```python
# Eager loading de relaciones para evitar N+1 queries
permissions = relationship(
    "Permission",
    lazy="selectin"  # Carga permisos automáticamente
)
```

3. **Paginación en Listados**
```python
# Siempre usar skip y limit
await service.get_all(skip=0, limit=100)
```

4. **Connection Pooling**
```python
# SQLAlchemy gestiona el pool de conexiones automáticamente
pool_pre_ping=True  # Verifica conexiones antes de usarlas
```

---

## 📊 Logging y Auditoría

### Logging Estructurado

El sistema implementa logging en múltiples niveles:

**Niveles de Log:**
- **DEBUG**: Información detallada para diagnóstico
- **INFO**: Eventos importantes (login, creación de recursos)
- **WARNING**: Situaciones inesperadas (fallo de email)
- **ERROR**: Errores que requieren atención
- **CRITICAL**: Errores graves del sistema

**Archivos de Log:**
- `logs/app.log` - Logs generales de la aplicación
- `logs/audit.log` - Trail de auditoría (dentro del mismo archivo)

**Ejemplo de Log:**
```
2024-02-17 15:30:45,123 - app.services.user_service - INFO - User created: 550e8400-e29b-41d4-a716-446655440000
2024-02-17 15:30:46,456 - audit - INFO - CREATED User (ID: 550e8400-e29b-41d4-a716-446655440000) by user 550e8400-e29b-41d4-a716-446655440001 - Email: newuser@example.com,  Username: newuser, Roles: 1
```

### Sistema de Auditoría

Todos los cambios quedan registrados en `audit_logs`:

**Acciones Registradas:**
- CREATE - Creación de recursos
- UPDATE - Actualización de recursos
- DELETE - Eliminación de recursos (soft delete)

**Información Capturada:**
- **user_id**: Quién hizo la acción
- **action**: Tipo de acción (CREATE, UPDATE, DELETE)
- **entity_type**: Tipo de entidad (User, Role, Permission)
- **entity_id**: ID de la entidad afectada
- **old_values**: Valores anteriores (para UPDATE)
- **new_values**: Valores nuevos (para UPDATE)
- **created_at**: Timestamp de la acción

**Ejemplo de Consulta Auditoría:**
```sql
-- Ver quién modificó el rol "Admin"
SELECT * FROM audit_logs 
WHERE entity_type = 'Role' 
AND action = 'UPDATE'
ORDER BY created_at DESC
LIMIT 10;

-- Ver todas las acciones de un usuario
SELECT * FROM audit_logs 
WHERE user_id = '550e8400-e29b-41d4-a716-446655440000'
ORDER BY created_at DESC;
```

### Acceso a Logs

**Ver logs en tiempo real:**
```bash
# En desarrollo (consola muestra logs automáticamente)
python -m uvicorn main:app --reload

# Monitorear archivo de log
tail -f logs/app.log

# En Windows PowerShell
Get-Content logs/app.log -Tail 50 -Wait
```

---

## 📧 Notificaciones

### Sistema de Email

El sistema puede enviar notificaciones por email para eventos importantes:

**Eventos que Generan Notificaciones:**
- Creación de usuario
- Creación de rol
- Actualización de rol
- Eliminación de rol

**Configuración de Email:**

En `.env`:
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@PythonFastAPI.com
```

**Obtener Contraseña de Aplicación (Gmail):**

1. Habilitar autenticación de 2 factores en Google Account
2. Ir a https://myaccount.google.com/apppasswords
3. Seleccionar "Mail" y "Windows Computer"
4. Copiar la contraseña de 16 caracteres
5. Usar en `SMTP_PASSWORD`

**Templates de Email:**

- **Usuario Creado**: Bienvenida con instrucciones
- **Rol Creado**: Notificación a administradores
- **Rol Actualizado**: Notificación de cambios

**Envío Asincrónico:**

Las notificaciones se envían sin bloquear la respuesta:

```python
# El email se envía en background
await notification_service.send_email(
    to_email="user@example.com",
    subject="Bienvenido",
    body="Email de bienvenida",
    html_body="<h1>Bienvenido</h1>"
)
```

---

## 🏗️ Mejores Prácticas

### 1. Arquitectura en Capas

```
┌──────────────────────────────────┐
│      API/Endpoints (Routes)      │ <- Maneja HTTP
├──────────────────────────────────┤
│    Services (Business Logic)     │ <- Lógica de negocio
├──────────────────────────────────┤
│  Repositories/Models (Database)  │ <- Acceso a datos
├──────────────────────────────────┤
│      Infrastructure (BD, Cache)  │ <- Servicios externos
└──────────────────────────────────┘
```

### 2. Principios SOLID

- **S**ingle Responsibility: Cada clase tiene una responsabilidad
- **O**pen/Closed: Abierto a extensión, cerrado a modificación
- **L**iskov Substitution: Subclases pueden reemplazar clases base
- **I**nterface Segregation: Interfaces específicas, no genéricas
- **D**ependency Inversion: Depender de abstracciones, no de implementaciones

### 3. Type Hints

Todo el código tiene type hints para mejor documentación:

```python
async def create_user(
    user_data: UserCreate,  # Input type
    db: Session = Depends(get_db),  # Dependency injection
) -> UserResponse:  # Return type
    """Crear nuevo usuario"""
    pass
```

### 4. Validación con Pydantic

```python
class UserCreate(BaseModel):
    email: EmailStr  # Valida formato de email
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)
```

### 5. Manejo de Errores

```python
try:
    # Lógica
    pass
except HTTPException:
    raise  # Re-raise HTTP exceptions
except Exception as e:
    logger.error(f"Error: {str(e)}")
    raise HTTPException(
        status_code=500,
        detail="Error del servidor"
    )
finally:
    db.rollback()  # Rollback en caso de error
```

### 6. Transacciones

```python
# Auto-commit es False, debe haber commit explícito
db.add(user)
db.commit()  # Guardar en BD
db.refresh(user)  # Obtener datos guardados
```

---

## 🐛 Troubleshooting

### Problema: "ERROR: relación 'users' no existe"

**Causa:** La base de datos no ha sido inicializada

**Solución:**
```bash
python seed_db.py
```

### Problema: "ConnectionRefusedError: [Errno 111] Connection refused (Redis)"

**Causa:** Redis no está corriendo

**Solución:**
```bash
# Iniciar Redis (macOS con Homebrew)
redis-server

# O con Docker
docker run -d -p 6379:6379 redis:latest

# Verificar
redis-cli ping  # Debe devolver PONG
```

### Problema: "FATAL: Ident authentication failed for user 'postgres'"

**Causa:** Contraseña de PostgreSQL incorrecta

**Solución:**
```bash
# Verificar que DATABASE_URL en .env es correcto
# postgresql://usuario:contraseña@localhost:5432/base_de_datos

# Resetear contraseña de PostgreSQL
psql -U postgres
ALTER USER postgres PASSWORD 'new_password';
```

### Problema: "ModuleNotFoundError: No module named 'app'"

**Causa:** El directorio de trabajo no es el correcto

**Solución:**
```bash
# Verificar que estás en la raíz del proyecto
ls -la main.py
python -m uvicorn main:app --reload
```

### Problema: "INVALID_TOKEN" al intentar con token

**Causa:** El token ha expirado o es inválido

**Solución:**
```bash
# Obtener nuevo token
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"admin@example.com\", \"password\": \"admin123456\"}"
```

### Problema: "Email notifications not working"

**Causa:** Credenciales SMTP incorrectas

**Solución:**
1. Verificar `SMTP_USER` y `SMTP_PASSWORD` en `.env`
2. Para Gmail, usar contraseña de aplicación, no la contraseña normal
3. Verificar que el puerto SMTP es correcto (587 para TLS)

---

## 📚 Recursos Adicionales

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [JWT.io](https://jwt.io/)
- [Redis Documentation](https://redis.io/documentation/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

## 📄 Licencia

Este proyecto está bajo licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 👥 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

---

## 📞 Soporte

Si encuentras problemas, por favor abre un issue en el repositorio.

---

**Última actualización:** Febrero 2024
**Versión:** 1.0.0
**Estado:** Producción
