# 🏗️ Arquitectura de la Aplicación

## 📐 Visión General

Esta aplicación sigue una **arquitectura en capas** con separación de responsabilidades basada en principios SOLID.

```
┌─────────────────────────────────────────────────────┐
│                   CLIENTE (HTTP)                     │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│            CAPA DE PRESENTACIÓN                     │
│  ├── API Endpoints (FastAPI Routes)                │
│  └── Middleware (Logging, CORS, etc)               │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│            CAPA DE SERVICIOS                        │
│  ├── UserService (Lógica de usuarios)              │
│  ├── RoleService (Lógica de roles)                 │
│  ├── PermissionService (Lógica de permisos)        │
│  ├── AuthService (Lógica de autenticación)         │
│  └── ValidationService (Reglas de negocio)         │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│        CAPA DE PERSISTENCIA (ORM)                   │
│  ├── SQLAlchemy Models                             │
│  ├── Repositories (Consultas a BD)                 │
│  └── Session Management                            │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│       CAPA DE INFRAESTRUCTURA                       │
│  ├── PostgreSQL (Base de Datos)                    │
│  ├── Redis (Caché)                                 │
│  ├── SMTP (Email)                                  │
│  └── Sistema de Archivos (Logs)                    │
└─────────────────────────────────────────────────────┘
```

---

## 🔄 Flujo de una Solicitud

```
Cliente hace solicitud HTTP
         ↓
┌─────────────────────────────────────┐
│ 1. Middleware de Logging            │
│    - Registra método y path         │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│ 2. Middleware de Autenticación      │
│    - Valida JWT token               │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│ 3. Endpoint (Route Handler)         │
│    - Recibe parámetros              │
│    - Valida con Pydantic            │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│ 4. Service Layer                    │
│    - Ejecuta lógica de negocio      │
│    - Verifica reglas                │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│ 5. Cache Check                      │
│    - ¿Datos en caché (Redis)?       │
│    - Sí → devolver                  │
│    - No → continuar                 │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│ 6. Database Query                   │
│    - Consultar PostgreSQL           │
│    - Guardar en caché               │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│ 7. Auditoría e Logging              │
│    - Registrar acción               │
│    - Registrar cambios              │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│ 8. Respuesta + Headers              │
│    - Serializar con Pydantic        │
│    - Agregar headers                │
└─────────────────────────────────────┘
         ↓
Cliente recibe respuesta HTTP
```

---

## 📦 Estructura del Código

### 1️⃣ Capa de Presentación (`app/api/endpoints/`)

**Responsabilidad:** Manejar solicitudes HTTP y respuestas

```python
# endpoints/users.py
@router.post("", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,                    # Validación Pydantic
    current_user = Depends(get_current_user), # Inyección de dependencias
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """Endpoint para crear usuario"""
    service = UserService(db, cache)
    return await service.create(user_data, current_user["sub"])
```

**Características:**
- ✅ Validación automática con Pydantic
- ✅ Documentación automática de OpenAPI
- ✅ Inyección de dependencias
- ✅ Manejo de errores HTTP

---

### 2️⃣ Capa de Servicios (`app/services/`)

**Responsabilidad:** Lógica de negocio y orquestación

```python
# services/user_service.py
class UserService:
    def __init__(self, db: Session, cache: CacheService):
        self.db = db
        self.cache = cache
    
    async def create(self, user_data: UserCreate, current_user_id: UUID):
        # Validar que no exista el usuario
        existing = self.db.query(User).filter(
            User.email == user_data.email
        ).first()
        if existing:
            raise HTTPException(409, "User already exists")
        
        # Hash de contraseña
        password_hash = SecurityService.hash_password(user_data.password)
        
        # Crear usuario
        user = User(
            email=user_data.email,
            password_hash=password_hash,
            created_by_id=current_user_id
        )
        self.db.add(user)
        self.db.commit()
        
        # Auditoría
        audit_logger.log_create("User", str(user.id), str(current_user_id))
        
        # Invalidar caché
        await self.cache.delete("users:all")
        
        return user
```

**Características:**
- ✅ Validación de reglas de negocio
- ✅ Manejo de transacciones
- ✅ Auditoría y logging
- ✅ Gestión de caché

---

### 3️⃣ Capa de Persistencia (`app/models/`)

**Responsabilidad:** Definir estructura de datos

```python
# models/user.py
class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    
    # Relaciones
    roles = relationship("Role", secondary=user_roles, lazy="selectin")
    
    # Auditoría
    created_by_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_by_id = Column(UUID(as_uuid=True))
    updated_at = Column(DateTime, onupdate=datetime.utcnow)
    deleted_by_id = Column(UUID(as_uuid=True))
    deleted_at = Column(DateTime)
```

**Características:**
- ✅ Relaciones bien definidas
- ✅ Índices en columnas críticas
- ✅ Auditoría en el modelo
- ✅ Type hints

---

### 4️⃣ Capa de Validación (`app/schemas/`)

**Responsabilidad:** Validar datos de entrada/salida

```python
# schemas/user.py
class UserCreate(BaseModel):
    email: EmailStr  # Valida formato de email
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)
    role_ids: List[UUID] = []

class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    username: str
    roles: List[RoleResponse]
    
    class Config:
        from_attributes = True  # Compatibilidad con ORM
```

**Características:**
- ✅ Validación automática de tipos
- ✅ Validadores personalizados
- ✅ Serialización a JSON
- ✅ Documentación de OpenAPI

---

### 5️⃣ Capa de Infraestructura

#### Base de Datos
```python
# core/database.py
engine = create_engine(DATABASE_URL, echo=DEBUG)
SessionLocal = sessionmaker(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

#### Caché
```python
# cache/redis.py
class CacheService:
    async def get(self, key: str) -> Optional[Any]:
        # Obtener del caché
        data = await self.redis_client.get(key)
        return json.loads(data) if data else None
    
    async def set(self, key: str, value: Any, ttl: int = 3600):
        # Guardar en caché
        await self.redis_client.setex(key, ttl, json.dumps(value))
```

#### Seguridad
```python
# core/security.py
class SecurityService:
    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)
    
    @staticmethod
    def create_access_token(data: Dict[str, Any]) -> str:
        # Generate JWT token
        return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)
```

---

## 🔐 Patrones de Seguridad

### 1. Autenticación JWT

```
Login Request
    ↓
Verificar Credenciales
    ↓
Generar JWT (Header.Payload.Signature)
    ↓
Enviar Token al Cliente
    ↓
Cliente envía Token en Authorization Header
    ↓
Servidor verifica Signature
    ↓
Si válido → Proceder
    ↓
Si inválido → 401 Unauthorized
```

### 2. Hashing de Contraseñas

```
Contraseña: "micontraseña"
    ↓
Bcrypt (12 rondas)
    ↓
Hash: $2b$12$R9h7cIPz0gi.URNNGH3He.OPST9/PgBkoryBAHxPMl...
    ↓
Guardar en BD (nunca la contraseña plana)
```

### 3. Auditoría

```
Cada acción registra:
├─ Quién (user_id)
├─ Qué (entity, action)
├─ Cuándo (timestamp)
└─ Cambios (old_values, new_values)
```

---

## ⚡ Optimizaciones

### Caché en Capas

```
1. Caché en Memoria (Python)
   - Rápido pero limitado
   
2. Caché Redis (Distribuido)
   - Más lento que memoria
   - Compartible entre procesos
   - TTL configurable
   
3. Base de Datos (Persistencia)
   - Slow pero definitivo
```

### Lazy Loading vs Eager Loading

```python
# Lazy Loading (default) - Consultas N+1
roles = db.query(Role).all()
for role in roles:
    print(role.permissions)  # Query por cada rol

# Eager Loading (mejor) - Una sola consulta
roles = db.query(Role).options(
    selectinload(Role.permissions)
).all()
```

### Índices de Base de Datos

```sql
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_roles_name ON roles(name);
CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
```

---

## 🧪 Testing (Recomendado Agregar)

```python
# tests/test_users.py
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_user(client: AsyncClient, auth_token: str):
    response = await client.post(
        "/api/v1/users",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User",
            "password": "password123"
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
```

---

## 📊 Diagrama de Dependencias

```
main.py
   ├── FastAPI
   │   ├── Middleware (Logging, CORS)
   │   ├── Routers
   │   │   ├── auth.router
   │   │   ├── users.router
   │   │   ├── roles.router
   │   │   └── permissions.router
   │   └── Events (Startup, Shutdown)
   │
   ├── Database (SQLAlchemy)
   │   ├── PostgreSQL
   │   └── Models
   │
   ├── Cache (Redis)
   │   └── CacheService
   │
   ├── Security
   │   ├── JWT Tokens
   │   └── Password Hashing
   │
   ├── Logging
   │   ├── Console Logger
   │   ├── File Logger
   │   └── Audit Logger
   │
   └── Notifications
       └── Email Service
```

---

## 🔄 Ciclo de Vida de la Aplicación

```
1. Inicio (Startup)
   ├─ Cargar configuración (.env)
   ├─ Conectar a Base de Datos
   ├─ Crear tablas (si no existen)
   ├─ Conectar a Redis
   └─ Inicializar loggers

2. Ejecución
   ├─ Aceptar solicitudes HTTP
   ├─ Procesar mediante capas
   ├─ Validar y ejecutar lógica
   ├─ Responder al cliente
   └─ Registrar en auditoría

3.Apagado (Shutdown)
   ├─ Cerrar conexión a BD
   ├─ Cerrar conexión a Redis
   └─ Escribir logs finales
```

---

## 💡 Principios SOLID Implementados

### S - Single Responsibility
- Cada clase tiene una responsabilidad
- `UserService` → maneja usuarios
- `AuthService` → maneja autenticación
- `CacheService` → maneja caché

### O - Open/Closed
- Abierto para extensión (agregar nuevos servicios)
- Cerrado para modificación (no cambiar existentes)

### L - Liskov Substitution
- Las interfaces pueden reemplazarse
- `CacheService` puede reemplazarse sin cambiar código

### I - Interface Segregation
- Interfaces específicas no genéricas
- No forzar a implementar métodos innecesarios

### D - Dependency Inversion
- Depende de abstracciones, no de implementaciones
- Inyección de dependencias en endpoints

---

## 📈 Escalabilidad

Para escalar horizontalmente:

1. **Múltiples procesos Uvicorn**
   ```bash
   python -m uvicorn main:app --workers 4
   ```

2. **Load Balancer (Nginx)**
   ```nginx
   upstream api {
       server localhost:8000;
       server localhost:8001;
       server localhost:8002;
   }
   ```

3. **Base de Datos Replicada**
   - Primary (write)
   - Replicas (read)

4. **Redis Cluster**
   - Sharding automático
   - Alta disponibilidad

5. **Logs Centralizados**
   - ELK Stack
   - Datadog
   - Splunk

---

## 🚀 Mejoras Futuras Recomendadas

- [ ] Agregar Rate Limiting
- [ ] Implementar GraphQL
- [ ] Agregar WebSockets
- [ ] Advanced permissions (granular)
- [ ] Soft deletes recovery endpoint
- [ ] Batch operations
- [ ] Bulk import/export
- [ ] Two-Factor Authentication
- [ ] OAuth2 integration
- [ ] API Versioning

---

**Última actualización:** Febrero 2024
