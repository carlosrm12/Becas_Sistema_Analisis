# 🎓 SAIB - Sistema de Análisis de Impacto de Becas

**v1.0.0-MVP** | Quito, Ecuador

Un sistema inteligente y compliant para evaluar el impacto de políticas de becas en instituciones de educación superior ecuatorianas, cumpliendo con regulaciones CACES y LOPDP.

---

## 📋 Características MVP

### ✅ Fase 1: Configuración Institucional

- Creación de períodos de evaluación
- Carga de padrón oficial de estudiantes becados
- Mapeo dinámico de variables (diccionario de preguntas)

### ✅ Fase 2: Ingesta de Datos

- Sincronización incremental de respuestas de encuestas
- Importación desde Google Forms / Microsoft Forms (CSV/Excel)
- Prevención automática de duplicados

### ✅ Fase 3: Validación y Procesamiento

- Validación estricta contra padrón oficial
- Aislamiento de excepciones en bandeja de revisión
- Motor ETL automatizado

### 🔒 Seguridad & Cumplimiento

- **LOPDP Compliant**: Anonimización de datos personales
- **DevPrivOps**: Privacidad desde el diseño
- **Local-First**: Opera localmente sin conexiones externas
- **Resiliente**: Tolerancia a apagones eléctricos (Ecuador)

---

## 🚀 Requisitos Previos

- **Docker** y **Docker Compose** (v3.8+)
- **Git** para clonar el repositorio

---

## 📦 Instalación Rápida

### 1. Clonar el Proyecto

```bash
git clone <repository-url>
cd saib
```

### 2. Levantar con Docker Compose

```bash
docker-compose up -d
```

**Esperar a que todos los contenedores estén saludables (~30 segundos)**

### 3. Acceder a la Aplicación

| Servicio         | URL                          | Descripción         |
| ---------------- | ---------------------------- | ------------------- |
| **Frontend**     | http://localhost:3000        | Interfaz web        |
| **API Docs**     | http://localhost:8000/docs   | Swagger interactivo |
| **Health Check** | http://localhost:8000/health | Estado del sistema  |
| **PostgreSQL**   | localhost:5432               | Base de datos       |

---

## 📚 Guía de Uso

### Paso 1: Crear Período de Evaluación

1. Navega a **"Crear Período"** en el menú lateral
2. Ingresa:
   - Nombre del período: `Semestre 2026-1`
   - Semestre académico: `Primer Semestre`
3. Haz clic en **"Crear Período"**
4. Selecciona el período creado

### Paso 2: Cargar Padrón Oficial

1. Ve a **"Gestionar Padrón"**
2. Prepara un CSV con formato:
   ```
   student_email,student_id_number,full_name,faculty,scholarship_type
   juan@universidad.edu,1234567890,Juan García,Ingeniería,Beca Académica
   maria@universidad.edu,0987654321,María López,Medicina,Beca Socioeconómica
   ```
3. Carga el archivo
4. Verifica el conteo de estudiantes

### Paso 3: Mapear Variables

1. Ve a **"Mapear Variables"**
2. Para cada pregunta del formulario, crea un mapeo:
   - **Pregunta Externa**: `¿La ayuda económica facilitó tu transporte?`
   - **Métrica Interna**: `Impacto_Movilidad`
   - **Tipo de Variable**: `Likert (1-5)`
3. El sistema abstrae cambios en el instrumento externo

### Paso 4: Sincronizar Encuestas

1. Exporta respuestas desde Google Forms o Microsoft Forms (CSV)
2. Ve a **"Sincronizar"**
3. Carga el archivo de respuestas
4. El sistema:
   - ✅ Detecta registros nuevos vs duplicados
   - ✅ Valida contra padrón oficial
   - ✅ Aisla anomalías en bandeja de excepciones
   - ✅ Calcula métricas automáticamente

5. Revisa la **Bandeja de Excepciones** si hay errores

### Paso 5: Revisar Dashboard

En la página principal:

- Estadísticas de validación
- Tasa de respuesta
- Duplicados detectados
- Excepciones pendientes

---

## 🏗️ Arquitectura Técnica

```
┌─────────────────────────────────────────────┐
│          Frontend React (3000)              │
│  - Dashboard interactivo                    │
│  - Formularios con validación               │
│  - Tablas dinámicas                         │
└────────────┬────────────────────────────────┘
             │ HTTP/REST
             ▼
┌─────────────────────────────────────────────┐
│      Backend FastAPI (8000)                 │
│  - Rutas API: /periods, /roster, /sync      │
│  - Motor ETL                                │
│  - Anonimización LOPDP                      │
└────────────┬────────────────────────────────┘
             │ SQL
             ▼
┌─────────────────────────────────────────────┐
│      PostgreSQL (5432)                      │
│  - 8 tablas relacionales                    │
│  - Volumen persistente local                │
│  - Índices optimizados                      │
└─────────────────────────────────────────────┘
```

### Stack Tecnológico

**Backend**:

- FastAPI (Python 3.11)
- SQLAlchemy ORM
- PostgreSQL 15
- Pandas (procesamiento)
- NLTK (NLP básico)

**Frontend**:

- React 18
- React Router 6
- Axios (HTTP client)
- Recharts (visualización)
- React Icons

**Infraestructura**:

- Docker & Docker Compose
- Contenedores con reinicio automático
- Volúmenes persistentes

---

## 📝 API Endpoints

### Períodos

```
POST   /api/v1/periods              Crear período
GET    /api/v1/periods              Listar períodos
GET    /api/v1/periods/{id}         Obtener período
PUT    /api/v1/periods/{id}         Actualizar período
DELETE /api/v1/periods/{id}         Eliminar período
```

### Padrón

```
POST   /api/v1/roster/{id}/upload   Cargar padrón CSV
GET    /api/v1/roster/{id}          Obtener padrón
GET    /api/v1/roster/{id}/count    Contar estudiantes
DELETE /api/v1/roster/{id}          Limpiar padrón
```

### Variables

```
POST   /api/v1/variables             Crear mapeo
GET    /api/v1/variables/{id}        Obtener mapeos
DELETE /api/v1/variables/{id}        Eliminar mapeo
```

### Sincronización

```
POST   /api/v1/sync/{id}/upload-responses   Cargar encuestas
GET    /api/v1/sync/{id}/responses          Obtener respuestas
GET    /api/v1/sync/{id}/exceptions         Obtener excepciones
PUT    /api/v1/sync/exceptions/{id}/resolve Resolver excepción
GET    /api/v1/sync/{id}/stats              Estadísticas
```

---

## 🛠️ Desarrollo Local (sin Docker)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configurar BD
export DATABASE_URL="postgresql://user:password@localhost:5432/saib_db"
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm start
```

---

## 📊 Estructura de Archivos

```
saib/
├── docker-compose.yml           # Orquestación
├── backend/
│   ├── main.py                 # Aplicación FastAPI
│   ├── models.py               # Modelos SQLAlchemy
│   ├── schemas.py              # Esquemas Pydantic
│   ├── database.py             # Configuración BD
│   ├── etl_processor.py        # Motor ETL
│   ├── routes_*.py             # Endpoints API
│   ├── config.py               # Configuración
│   ├── requirements.txt         # Dependencias
│   ├── Dockerfile              # Imagen backend
│   └── init_db.sql             # Schema BD
│
└── frontend/
    ├── public/
    │   └── index.html
    ├── src/
    │   ├── pages/              # Componentes de página
    │   ├── components/         # Componentes reutilizables
    │   ├── services/
    │   │   └── api.js         # Cliente HTTP
    │   ├── styles/
    │   │   └── global.css     # Estilos globales
    │   ├── App.jsx
    │   └── index.jsx
    ├── package.json
    ├── Dockerfile              # Imagen frontend
    └── .env
```

---

## 🔐 Seguridad (LOPDP)

### Anonimización Automática

El sistema anonimiza automáticamente:

- Nombres completos → `ANON_<hash>`
- Correos electrónicos → `ANON_<hash>`
- Números de identificación → `ANON_<hash>`

### Hermética de Red

- No requiere conexión a internet
- Opera en `localhost` únicamente
- No hay puertos abiertos al exterior

### Audit Log

Todas las acciones se registran:

- Quién hizo qué
- Cuándo
- Cantidad de registros afectados

---

## 🚨 Solución de Problemas

### Los contenedores no inician

```bash
docker-compose logs -f
```

Verifica que Puerto 5432, 8000, 3000 no estén en uso.

### Error de conexión a BD

```bash
docker-compose restart db
```

Espera 30 segundos y reinicia el backend.

### Frontend no carga

```bash
docker-compose restart frontend
```

Limpia cache del navegador (Ctrl+Shift+Delete).

---

## 📖 Documentación Adicional

- **PMBOK & WBS**: Ver documento constitutivo original
- **LOPDP**: https://www.registrospublicos.gob.ec
- **CACES**: https://www.caces.gob.ec
- **FastAPI Docs**: http://localhost:8000/docs

---

## 📞 Soporte

Para reportar problemas o contribuir:

1. Documenta el error con capturas
2. Incluye logs: `docker-compose logs backend`
3. Describe pasos para reproducir

---

## 📄 Licencia

Este proyecto es desarrollado para instituciones de educación superior ecuatorianas cumpliendo con normativas CACES y LOPDP.

---

**Desarrollado con ❤️ en Quito, Ecuador | 2026**
