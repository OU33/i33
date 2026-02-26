# ObraGastos — Plan de arranque por fases

## 1) Propuesta de estructura del repositorio

```text
/
├─ frontend/                         # Next.js App Router + TS + Tailwind + shadcn/ui
│  ├─ src/
│  │  ├─ app/
│  │  │  ├─ (auth)/login/page.tsx
│  │  │  ├─ (dashboard)/page.tsx
│  │  │  ├─ companies/[companyId]/...
│  │  │  └─ api/health/route.ts
│  │  ├─ components/
│  │  │  ├─ ui/                     # componentes shadcn
│  │  │  ├─ layout/
│  │  │  └─ domain/
│  │  ├─ lib/
│  │  │  ├─ api-client.ts
│  │  │  ├─ auth.ts
│  │  │  ├─ company-context.ts
│  │  │  └─ schemas.ts
│  │  ├─ hooks/
│  │  └─ styles/
│  ├─ public/
│  ├─ package.json
│  ├─ tailwind.config.ts
│  ├─ postcss.config.js
│  ├─ components.json               # shadcn
│  └─ tsconfig.json
│
├─ backend/                          # FastAPI + SQLAlchemy async + Alembic
│  ├─ app/
│  │  ├─ api/
│  │  │  ├─ deps.py
│  │  │  ├─ middleware/
│  │  │  │  └─ company_context.py
│  │  │  └─ v1/
│  │  │     ├─ auth.py
│  │  │     ├─ companies.py
│  │  │     ├─ projects.py
│  │  │     ├─ suppliers.py
│  │  │     ├─ invoices.py
│  │  │     ├─ labor.py
│  │  │     ├─ dashboard.py
│  │  │     ├─ exports.py
│  │  │     └─ search.py
│  │  ├─ core/
│  │  │  ├─ config.py
│  │  │  ├─ security.py
│  │  │  └─ logging.py
│  │  ├─ db/
│  │  │  ├─ session.py
│  │  │  ├─ base.py
│  │  │  └─ models/
│  │  │     ├─ company.py
│  │  │     ├─ user.py
│  │  │     ├─ membership.py
│  │  │     ├─ project.py
│  │  │     ├─ supplier.py
│  │  │     ├─ category.py
│  │  │     ├─ invoice.py
│  │  │     ├─ invoice_file.py
│  │  │     ├─ labor_entry.py
│  │  │     └─ audit_log.py
│  │  ├─ schemas/
│  │  ├─ services/
│  │  │  ├─ auth_service.py
│  │  │  ├─ invoice_service.py
│  │  │  ├─ duplicate_detection.py
│  │  │  ├─ storage_service.py
│  │  │  ├─ ocr/
│  │  │  │  ├─ extractor.py
│  │  │  │  ├─ pdf_text.py
│  │  │  │  ├─ tesseract_engine.py
│  │  │  │  └─ parser.py
│  │  │  └─ signed_urls.py
│  │  ├─ workers/
│  │  │  └─ ocr_worker.py
│  │  └─ main.py
│  ├─ alembic/
│  ├─ tests/
│  ├─ pyproject.toml
│  └─ alembic.ini
│
├─ infra/
│  ├─ docker/
│  │  ├─ backend.Dockerfile
│  │  ├─ frontend.Dockerfile
│  │  └─ ocr.Dockerfile
│  └─ postgres/init.sql
│
├─ docs/
│  ├─ architecture.md
│  ├─ api-contract.md
│  └─ obragastos-plan-faseado.md
│
├─ .env.example
├─ docker-compose.yml
├─ Makefile
└─ README.md
```

---

## 2) Lista de fases de implementación

### Fase 1 — Bootstrap técnico
- Inicializar monorepo con `frontend/`, `backend/`, `infra/`, `docs/`.
- Levantar `docker-compose` con PostgreSQL + MinIO + backend + frontend.
- Healthchecks de frontend/backend.

### Fase 2 — Base de datos y multitenancy
- Modelado inicial tenantizado (`company_id` en tablas de dominio).
- Middleware `X-Company-Id` + validación de membresía.
- Alembic migración inicial + índices por `company_id`.

### Fase 3 — Autenticación y autorización
- Registro/login básico (si aplica invitación, se incorpora después).
- JWT access + refresh, guardado en cookies `httpOnly`.
- Roles por empresa: `admin`, `accountant`, `viewer`.

### Fase 4 — Catálogos y obras
- CRUD de empresas (mínimo), obras, proveedores y categorías.
- Auditoría (`audit_log`) para operaciones críticas de escritura.

### Fase 5 — Facturas y almacenamiento
- Subida de archivos (PDF/imagen) a MinIO.
- Persistencia de metadatos y hash SHA256.
- Detección de duplicados por hash y por clave compuesta
  (`supplier + invoice_number + issue_date + base_amount`).

### Fase 6 — OCR semi-asistido
- Flujo: extraer → proponer → validar usuario.
- PDF con texto embebido: extracción sin OCR.
- PDF escaneado / imágenes: Tesseract OCR.

### Fase 7 — Mano de obra
- Entidades de empleados y partes diarios (días/horas por obra).
- Reportes de coste por obra y período.

### Fase 8 — Dashboards y buscador
- Dashboard por empresa y por obra.
- Buscador con filtros combinados (fecha, proveedor, categoría, obra, importe).

### Fase 9 — Exportaciones
- Exportación CSV/XLSX con columnas exactas:
  1. Empresa
  2. Categoría
  3. Total sin IVA
  4. IVA
  5. Total con IVA

### Fase 10 — Endurecimiento y QA
- Tests mínimos de API (pytest) + casos de aislamiento tenant.
- Revisión de seguridad (cookies, expiración, permisos, URLs firmadas).
- Observabilidad básica y documentación final.

---

## 3) Archivos iniciales a crear para arrancar backend y frontend

### Raíz
- `.env.example`
- `docker-compose.yml`
- `Makefile`
- `README.md`

### Backend (arranque mínimo)
- `backend/pyproject.toml`
- `backend/alembic.ini`
- `backend/app/main.py`
- `backend/app/core/config.py`
- `backend/app/db/session.py`
- `backend/app/api/v1/health.py`
- `backend/tests/test_health.py`

### Frontend (arranque mínimo)
- `frontend/package.json`
- `frontend/next.config.ts`
- `frontend/tsconfig.json`
- `frontend/postcss.config.js`
- `frontend/tailwind.config.ts`
- `frontend/src/app/layout.tsx`
- `frontend/src/app/page.tsx`
- `frontend/src/app/api/health/route.ts`

### Infra
- `infra/docker/backend.Dockerfile`
- `infra/docker/frontend.Dockerfile`

---

## 4) Decisiones de librerías exactas

### Frontend
- `next` (App Router) + `react` + `typescript`
- `tailwindcss` + `postcss` + `autoprefixer`
- `shadcn/ui` + `radix-ui`
- `react-hook-form` + `zod`
- `@tanstack/react-query` para data fetching y caché
- `axios` para cliente HTTP

### Backend
- `fastapi`
- `uvicorn[standard]`
- `sqlalchemy>=2.0` (modo async)
- `asyncpg` (driver PostgreSQL)
- `alembic`
- `pydantic>=2`
- `pydantic-settings`
- `python-jose[cryptography]` o `PyJWT` (JWT)
- `passlib[bcrypt]` (hash de contraseña)
- `python-multipart` (uploads)
- `boto3` o `minio` SDK (S3 compatible)
- `python-magic`/`filetype` (validación de tipo de archivo)

### OCR y documentos
- `pypdf` (detección/extracción de texto embebido)
- `pdf2image` (render de PDF escaneado a imagen)
- `pytesseract` + binario `tesseract-ocr`
- `Pillow`

### Exportación
- `openpyxl` (XLSX)
- `pandas` (opcional, sólo si simplifica transformaciones)

### Testing
- `pytest`
- `pytest-asyncio`
- `httpx` (test cliente async FastAPI)

---

## 5) Criterios de aceptación por fase

### Fase 1
- `docker compose up` inicia frontend/backend/postgres/minio sin errores.
- `/api/health` en backend responde `200`.

### Fase 2
- Todas las tablas de dominio tienen `company_id` + FK a `companies`.
- Requests sin `X-Company-Id` fallan con `400/401` según corresponda.
- Requests con empresa no miembro fallan con `403`.

### Fase 3
- Login devuelve sesión válida (access + refresh) vía cookies `httpOnly`.
- Expiración y refresco funcionales.
- Endpoints protegidos por rol funcionan según matriz de permisos.

### Fase 4
- CRUD de obras/proveedores/categorías operativo y aislado por tenant.
- Escrituras generan registro en `audit_log`.

### Fase 5
- Archivo subido a MinIO y metadatos guardados en DB.
- Se detecta duplicado por SHA256.
- Se detecta duplicado por clave compuesta incluso si cambia el archivo.

### Fase 6
- PDF con texto embebido se procesa sin invocar Tesseract.
- Imagen/PDF escaneado se procesa con Tesseract.
- Usuario puede confirmar/editar campos extraídos antes de guardar.

### Fase 7
- Registro de horas/días por empleado y obra.
- Consulta agregada por obra y rango de fechas.

### Fase 8
- Dashboard empresa muestra KPIs de gasto.
- Dashboard obra muestra gasto y mano de obra filtrable.
- Buscador devuelve resultados correctos con filtros combinados.

### Fase 9
- CSV y XLSX exportan exactamente estas columnas y orden:
  `Empresa`, `Categoría`, `Total sin IVA`, `IVA`, `Total con IVA`.

### Fase 10
- Test suite mínima pasa (`pytest`).
- Casos de aislamiento tenant cubiertos (lectura y escritura).
- URLs firmadas de preview/descarga expiran correctamente.
