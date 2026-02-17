# 🚀 Guía de Despliegue en Producción

## 📋 Requisitos de Servidor

### Especificación Mínima
- **CPU:** 2 cores
- **RAM:** 2 GB
- **Disco:** 20 GB SSD
- **OS:** Ubuntu 20.04+, CentOS 8+, o Windows Server 2019+

### Especificación Recomendada
- **CPU:** 4 cores
- **RAM:** 4-8 GB
- **Disco:** 50 GB+ SSD
- **BD:** PostgreSQL 12+ con backups diarios

---

## 🔧 Instalación en Producción

### 1. Preparar Servidor

```bash
# Actualizar sistema
sudo apt update && apt upgrade -y

# Instalar dependencias
sudo apt install -y python3.10 python3-pip python3-venv
sudo apt install -y postgresql postgresql-contrib
sudo apt install -y redis-server nginx supervisor

# Crear usuario para la app
sudo useradd -m -s /bin/bash PythonFastAPI
sudo su - PythonFastAPI
```

### 2. Clonar Proyecto

```bash
cd ~
git clone <your-repo-url>
cd PythonFastAPI

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Configurar Variables de Entorno

```bash
# Crear archivo .env
cat > .env << EOF
# Database
DATABASE_URL=postgresql://flask_user:strong_password_here@localhost:5432/python_flash_prod

# Security
SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Redis
REDIS_URL=redis://localhost:6379/0

# App Config
APP_NAME=PythonFastAPI API
APP_VERSION=1.0.0
DEBUG=False
ENVIRONMENT=production

# Logging
LOG_LEVEL=WARNING
LOG_FILE=/var/log/PythonFastAPI/app.log

# CORS
ALLOWED_ORIGINS=["https://yourdomain.com"]

# Email
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@yourdomain.com
EOF

# Proteger archivo
chmod 600 .env
```

### 4. Configurar Base de Datos

```bash
# Conectar a PostgreSQL
sudo -i -u postgres psql

# En psql:
CREATE DATABASE python_flash_prod;
CREATE USER flask_user WITH PASSWORD 'strong_password_here';
GRANT ALL PRIVILEGES ON DATABASE python_flash_prod TO flask_user;
\q
```

### 5. Inicializar Datos

```bash
# Crear tablas e insertar datos iniciales
python seed_db.py

# Verificar
python -c "from app.models import User; from app.core.database import SessionLocal; db = SessionLocal(); print(f'Usuarios: {db.query(User).count()}')"
```

---

## 🌐 Configurar Nginx

### Crear Archivo de Configuración

```bash
sudo tee /etc/nginx/sites-available/PythonFastAPI << EOF
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Redirigir HTTP a HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # Certificados SSL (usar Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Configuración SSL
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Logging
    access_log /var/log/nginx/PythonFastAPI_access.log;
    error_log /var/log/nginx/PythonFastAPI_error.log;

    # Proxy a la aplicación
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header X-Forwarded-Host \$server_name;

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;

        # WebSocket support (si se agrega)
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # Health check
    location /health {
        proxy_pass http://127.0.0.1:8000;
        access_log off;
    }
}
EOF

# Habilitar sitio
sudo ln -s /etc/nginx/sites-available/PythonFastAPI /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Configurar SSL con Let's Encrypt

```bash
# Instalar certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtener certificado
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renovación
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

---

## 👷 Configurar Supervisor

### Crear Archivo de Configuración

```bash
sudo tee /etc/supervisor/conf.d/PythonFastAPI.conf << EOF
[program:PythonFastAPI]
directory=/home/PythonFastAPI/PythonFastAPI
command=/home/PythonFastAPI/PythonFastAPI/venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000 --workers 4

user=PythonFastAPI
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/PythonFastAPI/supervisor.log

environment=PATH="/home/PythonFastAPI/PythonFastAPI/venv/bin"

# Límites
numprocs=1
process_name=%(program_name)s
startsecs=10
stopasgroup=true
killasgroup=true
EOF

# Actualizar supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start PythonFastAPI

# Verificar
sudo supervisorctl status PythonFastAPI
```

### Monitorear

```bash
# Ver logs
sudo tail -f /var/log/PythonFastAPI/supervisor.log

# Ver estado
sudo supervisorctl status

# Reiniciar
sudo supervisorctl restart PythonFastAPI
```

---

## 📊 Configurar Monitoreo

### 1. Crear Directorio de Logs

```bash
sudo mkdir -p /var/log/PythonFastAPI
sudo chown PythonFastAPI:PythonFastAPI /var/log/PythonFastAPI
sudo chmod 755 /var/log/PythonFastAPI
```

### 2. Logrotate

```bash
sudo tee /etc/logrotate.d/PythonFastAPI << EOF
/var/log/PythonFastAPI/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 PythonFastAPI PythonFastAPI
    sharedscripts
    postrotate
        supervisorctl restart PythonFastAPI > /dev/null
    endscript
}
EOF
```

### 3. Monitoreo del Sistema

```bash
# Instalar herramientas
sudo apt install -y htop iotop nethogs

# Monitorear
htop  # Ver procesos
iotop  # Ver I/O
nethogs  # Ver red
```

---

## 🔐 Seguridad en Producción

### 1. Firewall

```bash
# Habilitar UFW
sudo ufw enable
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Permitir tráfico
sudo ufw allow ssh
sudo ufw allow http
sudo ufw allow https

# Verificar reglas
sudo ufw status
```

### 2. Contraseñas Fuertes

```bash
# Cambiar contraseña PostgreSQL
sudo -i -u postgres psql
ALTER USER flask_user WITH PASSWORD 'very_strong_password_with_special_chars!@#$%^&*()';
```

### 3. Backups Automáticos

```bash
# Crear script de backup
sudo tee /usr/local/bin/backup-PythonFastAPI.sh << 'EOF'
#!/bin/bash

BACKUP_DIR="/backups/PythonFastAPI"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="python_flash_prod"

mkdir -p $BACKUP_DIR

# Backup de BD
sudo -u postgres pg_dump $DB_NAME | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Mantener solo últimos 30 días
find $BACKUP_DIR -name "db_*.sql.gz" -mtime +30 -delete

echo "Backup completado: db_$DATE.sql.gz"
EOF

# Hacer ejecutable
sudo chmod +x /usr/local/bin/backup-PythonFastAPI.sh

# Agregar a crontab
sudo tee -a /var/spool/cron/crontabs/root << 'EOF'
# Backup diario a las 2 AM
0 2 * * * /usr/local/bin/backup-PythonFastAPI.sh
EOF
```

### 4. Actualizar Sistema

```bash
# Actualizar regularmente
sudo apt update && apt upgrade -y

# Instalar seguridad automática
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

---

## 📈 Optimización

### 1. Configurar PostgreSQL

```bash
# Editar postgresql.conf
sudo nano /etc/postgresql/12/main/postgresql.conf

# Configuraciones recomendadas:
shared_buffers=256MB                    # 25% de RAM
effective_cache_size=1GB                # 50-75% de RAM
work_mem=16MB                           # RAM / max_connections
maintenance_work_mem=64MB
max_connections=200
max_wal_size=2GB
checkpoint_completion_target=0.9

# Restart
sudo systemctl restart postgresql
```

### 2. Configurar Redis

```bash
# Editar redis.conf
sudo nano /etc/redis/redis.conf

# Configuraciones:
maxmemory 1gb
maxmemory-policy allkeys-lru
appendonly yes
appendfsync everysec

# Restart
sudo systemctl restart redis-server
```

### 3. Tuning de Uvicorn

```bash
# En supervisor.conf, cambiar workers:
command=/home/PythonFastAPI/PythonFastAPI/venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000 --workers 4 --worker-class uvicorn.workers.UvicornWorker

# Cambiar 4 según número de cores CPU
# N workers = (2 * CPU_cores) + 1
```

---

## 🔍 Verificación Post-Despliegue

### 1. Health Check

```bash
# Local
curl http://localhost:8000/health

# Remoto
curl https://yourdomain.com/health

# Debería devolver:
# {"status": "healthy", "app": "PythonFastAPI API", "version": "1.0.0"}
```

### 2. Verificar Servicios

```bash
# PostgreSQL
sudo systemctl status postgresql

# Redis
sudo systemctl status redis-server

# Nginx
sudo systemctl status nginx

# Supervisor
sudo supervisorctl status PythonFastAPI
```

### 3. Ver Logs

```bash
# Aplicación
tail -f /var/log/PythonFastAPI/app.log

# Nginx access
tail -f /var/log/nginx/PythonFastAPI_access.log

# Nginx errors
tail -f /var/log/nginx/PythonFastAPI_error.log

# Supervisor
tail -f /var/log/PythonFastAPI/supervisor.log
```

---

## 📈 Escalamiento Horizontal

### 1. Múltiples Servidores

```
┌─────────────────┐
│ Nginx (Balancer)│
└────┬─────────┬──┘
     │         │
┌────▼─┐   ┌──▼───┐
│ App 1│   │ App 2│
└──────┘   └──────┘
     │         │
┌────▼─────────▼──┐
│  PostgreSQL     │
│  (Primary)      │
└─────────────────┘
```

### 2. Configurar Load Balancer

```bash
# En Nginx principal
upstream PythonFastAPI_backend {
    server app1.internal:8000;
    server app2.internal:8000;
    server app3.internal:8000;
    
    least_conn;  # Algoritmo de balanceo
}

server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://PythonFastAPI_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### 3. Compartir Caché Redis

- Redis debe ser centralizado en ambos servidores

---

## 📊 Monitoreo Avanzado

### ELK Stack (Logs Centralizados)

```bash
# Instalar Elasticsearch, Logstash, Kibana
# Ver documentación oficial

# Configurar Logstash para leer logs de app
# Visualizar en Kibana
```

### Prometheus + Grafana

```bash
# Agregar métricas a FastAPI
pip install prometheus-client

# En main.py:
from prometheus_client import Counter, Histogram
REQUEST_COUNT = Counter('app_requests_total', 'Total requests')
REQUEST_TIME = Histogram('app_request_time_seconds', 'Request time')
```

---

## 🆘 Troubleshooting

### Error: "Connection refused" a PostgreSQL

```bash
# Verificar que PostgreSQL corre
sudo systemctl status postgresql

# Ver logs
sudo tail -f /var/log/postgresql/postgresql.log

# Restart
sudo systemctl restart postgresql
```

### Error: "Cannot connect to Redis"

```bash
# Verificar que Redis corre
sudo systemctl status redis-server

# Ver logs
sudo tail -f /var/log/redis/redis-server.log

# Probar conexión
redis-cli ping  # Debería devolver PONG
```

### Error: "504 Gateway Timeout"

```bash
# En Nginx, aumentar timeout:
proxy_connect_timeout 120s;
proxy_send_timeout 120s;
proxy_read_timeout 120s;

# Restart Nginx
sudo systemctl restart nginx
```

### Bajos Rendimiento

```bash
# Ver CPU
top

# Ver memoria
free -h

# Ver I/O
iostat -x 1

# Ver red
nethogs

# Aumentar workers si CPU no al 100%
# Aumentar RAM si memoria alta
```

---

## 📋 Checklist de Despliegue

- [ ] Servidor preparado
- [ ] Proyecto clonado
- [ ] Dependencias instaladas
- [ ] .env configurado
- [ ] PostgreSQL instalado y configurado
- [ ] Redis instalado y configurado
- [ ] Base de datos inicializada
- [ ] Nginx configurado
- [ ] SSL/TLS habilitado
- [ ] Supervisor configurado
- [ ] Firewall habilitado
- [ ] Backups configurados
- [ ] Monitoreo activado
- [ ] Health check funciona
- [ ] Logs configurados
- [ ] Documentación actualizada

---

## 🔗 Enlaces Útiles

- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Uvicorn Configuration](https://www.uvicorn.org/settings/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)
- [Redis Docs](https://redis.io/documentation)
- [Nginx Docs](https://nginx.org/en/docs/)
- [Let's Encrypt](https://letsencrypt.org/)
- [Supervisor](http://supervisord.org/)

---

**Última actualización:** Febrero 2024  
**Estado:** Production Ready
