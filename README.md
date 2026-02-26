# ObraGastos

Aplicación multiempresa para gestión de gastos de obra con backend FastAPI y frontend Next.js.

## Stack
- Frontend: Next.js (App Router) + TypeScript + Tailwind
- Backend: FastAPI + SQLAlchemy async + Alembic + Pydantic v2
- DB: PostgreSQL
- Storage: MinIO (S3 compatible)
- OCR: pypdf + pytesseract + pdf2image (fallback controlado)

## Arranque local (Docker Compose)
1. Crear variables de entorno:
   ```bash
   cp .env.example .env
   ```
2. Levantar servicios:
   ```bash
   docker compose up --build
   ```
3. URLs:
   - Frontend: http://localhost:3000
   - Backend: http://localhost:8000
   - Backend health: http://localhost:8000/api/health
   - MinIO console: http://localhost:9001

## Migraciones y seed demo
Con compose levantado:
```bash
docker compose exec backend alembic upgrade head
docker compose exec backend python scripts/seed_demo.py
```

## Flujo principal E2E esperado
1. Register/Login en `/register` o `/login`.
2. Seleccionar empresa activa en el `CompanySwitcher`.
3. Crear obra en `/projects`.
4. Crear proveedor en `/vendors`.
5. Crear factura manual en `/invoices/new`.
6. (Opcional) Crear factura por OCR en `/invoices/new` modo OCR.
7. Confirmar factura en `/invoices/{id}`.
8. Revisar dashboard empresa en `/dashboard`.
9. Exportar CSV/XLSX en `/exports`.

## Checklist manual de QA final
- [ ] Auth multiusuario: usuarios distintos pueden iniciar sesión.
- [ ] Aislamiento por empresa: con `X-Company-Id` no hay lectura/escritura cruzada.
- [ ] RBAC: `viewer` no puede crear invitaciones ni partes de mano de obra.
- [ ] OCR imagen: `/api/invoices/ocr-extract` devuelve `proposed_fields` y confidencias.
- [ ] OCR PDF con texto embebido: extracción sin OCR por tesseract.
- [ ] Duplicados: aviso por SHA256 y detección por campos de factura.
- [ ] Dashboards: empresa y obra muestran KPIs y categoría “Mano de obra”.
- [ ] Export CSV/XLSX: columnas exactas y descargables.

## Comandos útiles
```bash
make up
make down
make logs
make backend-test
make backend-alembic-current
make backend-alembic-upgrade
```

## Tests backend
Local (sin docker):
```bash
cd backend
python -m pip install -e .[dev]
pytest -q
```

Con docker:
```bash
docker compose run --rm backend pytest -q
```
