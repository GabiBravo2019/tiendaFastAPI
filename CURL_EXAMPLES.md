# API Request Examples (cURL)

Esta guía contiene ejemplos de cURL para probar todos los endpoints de la API.

## 📋 Índice

- [Autenticación](#autenticación)
- [Usuarios](#usuarios)
- [Roles](#roles)
- [Permisos](#permisos)

## 🔐 Autenticación

### Login y Obtener Token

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

### Refrescar Token

```bash
curl -X POST "http://localhost:8000/api/v1/auth/refresh" \
  -H "Content-Type: application/json" \
  -d "{
    \"refresh_token\": \"YOUR_REFRESH_TOKEN_HERE\"
  }"
```

---

## 👥 Usuarios

**Variable placeholder:** `YOUR_ACCESS_TOKEN` - Reemplaza con el token obtenido en login

### Obtener Usuario Actual

```bash
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Listar Todos los Usuarios

```bash
curl -X GET "http://localhost:8000/api/v1/users?skip=0&limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Obtener Usuario por ID

```bash
curl -X GET "http://localhost:8000/api/v1/users/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Crear Nuevo Usuario

```bash
curl -X POST "http://localhost:8000/api/v1/users" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"newuser@example.com\",
    \"username\": \"newuser\",
    \"full_name\": \"New User Name\",
    \"password\": \"securepassword123\",
    \"role_ids\": []
  }"
```

### Actualizar Usuario

```bash
curl -X PUT "http://localhost:8000/api/v1/users/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"full_name\": \"Updated Name\",
    \"password\": \"newpassword123\",
    \"is_active\": true
  }"
```

### Eliminar Usuario

```bash
curl -X DELETE "http://localhost:8000/api/v1/users/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🎭 Roles

### Listar Todos los Roles

```bash
curl -X GET "http://localhost:8000/api/v1/roles?skip=0&limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Obtener Rol por ID

```bash
curl -X GET "http://localhost:8000/api/v1/roles/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Crear Nuevo Rol

```bash
curl -X POST "http://localhost:8000/api/v1/roles" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Editor\",
    \"description\": \"Editor role with edit permissions\",
    \"permission_ids\": [
      \"550e8400-e29b-41d4-a716-446655440002\",
      \"550e8400-e29b-41d4-a716-446655440003\"
    ]
  }"
```

### Actualizar Rol

```bash
curl -X PUT "http://localhost:8000/api/v1/roles/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"description\": \"Updated role description\",
    \"permission_ids\": [
      \"550e8400-e29b-41d4-a716-446655440002\"
    ],
    \"is_active\": true
  }"
```

### Eliminar Rol

```bash
curl -X DELETE "http://localhost:8000/api/v1/roles/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🔑 Permisos

### Listar Todos los Permisos

```bash
curl -X GET "http://localhost:8000/api/v1/permissions?skip=0&limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Obtener Permiso por ID

```bash
curl -X GET "http://localhost:8000/api/v1/permissions/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Crear Nuevo Permiso

```bash
curl -X POST "http://localhost:8000/api/v1/permissions" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Delete Post\",
    \"code\": \"delete_post\",
    \"description\": \"Permission to delete posts\"
  }"
```

### Actualizar Permiso

```bash
curl -X PUT "http://localhost:8000/api/v1/permissions/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Delete Blog Post\",
    \"description\": \"Permission to delete blog posts\",
    \"is_active\": true
  }"
```

### Eliminar Permiso

```bash
curl -X DELETE "http://localhost:8000/api/v1/permissions/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 💡 Tips Útiles

### Obtener IDs de Permisos Disponibles

```bash
# Listar todos los permisos para ver sus IDs
curl -X GET "http://localhost:8000/api/v1/permissions" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" | jq '.[] | {id, name, code}'
```

### Usar Pretty Print con jq

```bash
# Instalar jq: https://stedolan.github.io/jq/
curl -X GET "http://localhost:8000/api/v1/users" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" | jq '.'
```

### Incluir Headers en Respuesta

```bash
# Ver headers de respuesta
curl -i -X GET "http://localhost:8000/health"
```

### Guardar Respuesta en Archivo

```bash
curl -X GET "http://localhost:8000/api/v1/users" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  > users.json
```

---

## 🧪 Flujo Completo de Prueba

```bash
#!/bin/bash

# 1. Login
TOKEN_RESPONSE=$(curl -s -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"admin@example.com\", \"password\": \"admin123456\"}")

TOKEN=$(echo $TOKEN_RESPONSE | jq -r '.access_token')

# 2. Obtener usuario actual
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer $TOKEN" | jq '.'

# 3. Listar usuarios
curl -X GET "http://localhost:8000/api/v1/users?skip=0&limit=5" \
  -H "Authorization: Bearer $TOKEN" | jq '.'

# 4. Listar roles
curl -X GET "http://localhost:8000/api/v1/roles?skip=0&limit=5" \
  -H "Authorization: Bearer $TOKEN" | jq '.'
```

---

## ⚠️ Manejo de Errores

### Error 401 - No Autorizado
```
{
  "detail": "Invalid authentication credentials"
}
```
**Solución:** Token inválido o expirado, volver a hacer login

### Error 404 - No Encontrado
```
{
  "detail": "User not found"
}
```
**Solución:** El ID proporcionado no existe

### Error 409 - Conflicto
```
{
  "detail": "User with email 'admin@example.com' already exists"
}
```
**Solución:** El recurso ya existe, usar ID diferente

### Error 422 - Validación
```
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "invalid email format",
      "type": "value_error.email"
    }
  ]
}
```
**Solución:** Validar el formato de los datos enviados
