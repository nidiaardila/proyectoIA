# Asistente de RRHH y Políticas Internas

Servicio que responde preguntas sobre el reglamento interno de RRHH con trazabilidad y fuentes, junto a una interfaz web mínima para probarlo en contenedores. Los datos de prueba son simulados.

## Requisitos

- Docker con Docker Compose (`docker compose version`).
- Puertos `8000` y `8080` libres en el equipo.

## Configuración

1. Copia la plantilla de variables dentro de `api/`:
   ```bash
   cp .env.example .env
   ```
2. Completa los valores en `.env` (este archivo está en `.gitignore` y `.dockerignore`, nunca se sube a Git):
   - `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía: el servicio arranca igual y `/salud` informa `"sin clave"`.
   - `ENTORNO` (configuración): `desarrollo` o `produccion` (por omisión `desarrollo`).

## Cómo arrancar

Desde la carpeta `api/`:

```bash
docker compose up -d --build
```

Direcciones disponibles:
- API y documentación interactiva: http://127.0.0.1:8000/docs
- Estado de salud y configuración: http://127.0.0.1:8000/salud
- Interfaz web: http://127.0.0.1:8080

## Cómo comprobar que funciona

1. Verifica que ambos servicios estén sanos (`healthy`):
   ```bash
   docker compose ps
   ```
2. Comprueba `/salud`:
   ```bash
   curl -s http://127.0.0.1:8000/salud
   ```
3. Abre http://127.0.0.1:8080 en el navegador, escribe `¿Cuántos días de vacaciones tengo?` y pulsa **Preguntar**: debe responder citando `docs/reglamento_interno_rrhh.txt`.

## Cómo detener

```bash
docker compose down
```

## Problemas frecuentes

- **`Bind for 0.0.0.0:8000 failed: port is already allocated`**: otro proceso (como `uvicorn` local) ocupa el puerto `8000`. Detenlo o cambia el puerto izquierdo en `compose.yml`.
- **`/salud` dice `"modelo": "sin clave"`**: es normal si dejaste `GEMINI_API_KEY=` vacía en `.env`. Si la agregas, recrea los contenedores con `docker compose up -d`.
- **La interfaz devuelve `502`**: la API aún no está lista o falló; revisa `docker compose logs api`.