# Simulador de Perdidas EM

Aplicacion web profesional y compacta para simulacion de perdidas electromagneticas en sistemas electricos/electronicos, construida con **Python**, **Streamlit**, **Plotly**, **Pandas** y **NumPy**.

## Caracteristicas

- Interfaz principal simplificada con parametros, KPIs, una grafica principal, diagnostico y exportacion basica.
- Simulador interactivo con entradas para voltaje, corriente, resistencia, frecuencia, longitud, area, material, temperatura, potencia, campo magnetico y tipo de sistema.
- Calculos de Ley de Ohm, potencia, perdidas Joule, resistencia geometrica, caida de tension, densidad de corriente, skin effect, perdidas magneticas y eficiencia energetica.
- Grafica interactiva Plotly para sensibilidad de perdidas y eficiencia.
- Base de materiales conductores: cobre, aluminio, plata, oro e hierro.
- Exportacion basica a PDF tecnico y CSV.
- Arquitectura modular lista para ampliar.

## Estructura

```text
electromagnetic_loss_simulator/
├── app.py
├── requirements.txt
├── README.md
├── assets/
│   ├── logo.png
│   └── styles.css
├── modules/
│   ├── calculations.py
│   ├── graphics.py
│   ├── exporters.py
│   ├── materials.py
│   └── validations.py
├── data/
│   └── materials_database.csv
├── exports/
└── pages/
    └── simulator.py
```

## Instalacion local

Desde la carpeta donde esta este proyecto:

```powershell
cd electromagnetic_loss_simulator
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

En macOS/Linux:

```bash
cd electromagnetic_loss_simulator
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

La aplicacion quedara disponible normalmente en:

```text
http://localhost:8501
```

## Despliegue

### Streamlit Community Cloud

1. Suba el proyecto a un repositorio Git.
2. Cree una nueva app en Streamlit Community Cloud.
3. Seleccione `electromagnetic_loss_simulator/app.py` como archivo principal.
4. Streamlit instalara las dependencias desde `requirements.txt`.

### Servidor o VM

```bash
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

### Docker sugerido

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY electromagnetic_loss_simulator/ .
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0", "--server.port", "8501"]
```

## Modelo fisico implementado

El simulador incluye formulas comentadas en `modules/calculations.py`:

- Ley de Ohm: `V = I R`
- Corriente por resistencia: `I = V / R`
- Potencia: `P = V I`
- Perdidas resistivas: `P_loss = I^2 R`
- Resistencia de conductor: `R = rho L / A`
- Correccion termica de resistividad: `rho(T) = rho0 [1 + alpha(T - T0)]`
- Eficiencia: `eta = P_salida / P_entrada * 100`
- Skin depth: `delta = sqrt(2 rho / (omega mu))`
- Perdidas magneticas simplificadas tipo Steinmetz.

## Ampliacion

- Para agregar materiales, edite `data/materials_database.csv`.
- Para agregar formulas, use `modules/calculations.py`.
- Para nuevas visualizaciones, use `modules/graphics.py`.
- Para reportes adicionales, extienda `modules/exporters.py`.
- Para reglas de diagnostico, edite `modules/validations.py`.

## Nota tecnica

Este software es adecuado para analisis preliminar, comparacion de escenarios, formacion y preingenieria. Para diseno certificado debe complementarse con normativa aplicable, geometria real, condiciones de instalacion, ventilacion, aislamiento, mediciones de campo y validacion por ingenieria responsable.
