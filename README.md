# JPV — Agente de Auditoría de Informes v1.1

Herramienta de revisión automática de informes de liquidación de seguros industriales.

## Despliegue en Streamlit Cloud

### Paso 1 — Subir a GitHub
1. Crea un repositorio nuevo en github.com (puede ser privado)
2. Sube estos archivos:
   - `app.py`
   - `requirements.txt`
   - `.streamlit/config.toml`

### Paso 2 — Conectar Streamlit Cloud
1. Ve a share.streamlit.io
2. Inicia sesión con tu cuenta GitHub
3. Haz clic en "New app"
4. Selecciona el repositorio, rama `main`, archivo `app.py`
5. Haz clic en "Deploy"

### Paso 3 — Configurar la API key (opcional pero recomendado)
Para que los usuarios no tengan que ingresar la API key cada vez:
1. En Streamlit Cloud, ve a Settings → Secrets
2. Agrega:
```
ANTHROPIC_API_KEY = "sk-ant-tu-clave-aqui"
```
3. En `app.py`, reemplaza la línea del text_input por:
```python
import os
api_key = os.environ.get("ANTHROPIC_API_KEY", "")
```

## Uso
1. Ingresa la API key de Anthropic (o configúrala como secret)
2. Sube el informe a auditar (PDF o DOCX)
3. Opcionalmente sube la planilla maestra XLSX
4. Selecciona las categorías a revisar
5. Haz clic en "Auditar informe"

## Categorías de revisión
- Identificación del caso
- Cruce con planilla maestra
- Fechas y cronología
- Aritmética de reserva
- Consistencia interna
- Campos obligatorios
- Redacción y ortografía
- Fotografías
