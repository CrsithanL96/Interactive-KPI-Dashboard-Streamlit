# 02 — Dashboard de KPIs (Streamlit)

Dashboard interactivo para explorar ventas y KPIs con filtros.

## Instalación
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## Ejecutar
```bash
streamlit run src/app.py
```

**Qué revisar para “prueba real”**
- Los filtros cambian KPIs en tiempo real
- Se muestran series mensuales y revenue por categoría
- Tabla de Top productos
