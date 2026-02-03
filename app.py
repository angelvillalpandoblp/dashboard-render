import os
import json
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import plotly.express as px
import plotly.utils
from flask import Flask, render_template

app = Flask(__name__)

def obtener_datos_google_sheets():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    
    # Manejo de credenciales (Variable de entorno para Render o local)
    google_env = os.environ.get('GOOGLE_JSON')
    if google_env:
        info_dict = json.loads(google_env)
        creds = ServiceAccountCredentials.from_json_keyfile_dict(info_dict, scope)
    else:
        creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)

    client = gspread.authorize(creds)

    try:
        # 1. Abre el archivo principal
        spreadsheet = client.open("Seguimiento de inventarios")
        
        # 2. Abre la hoja específica por su nombre
        sheet = spreadsheet.worksheet("Gaveta 1. Gabinete de herramientas")
        
        # 3. Obtener todos los valores
        data = sheet.get_all_records()
        return pd.DataFrame(data)
    except Exception as e:
        print(f"Error al acceder a la hoja: {e}")
        return pd.DataFrame()

@app.route('/')
def index():
    df = obtener_datos_google_sheets()

    if df.empty:
        return "<h1>Error: No se pudo leer la hoja 'Gaveta 1. Gabinete de herramientas'.</h1>"

    # --- CREAR LA GRÁFICA ---
    # Usamos las columnas A (Mes) y E (% de encontrados)
    col_x = "Mes"
    col_y = "% de encontrados"

    # Limpieza básica: Asegurarse de que el % sea numérico por si tiene el símbolo '%'
    if col_y in df.columns:
        # Si los datos vienen como "80%", los convertimos a número 80
        df[col_y] = df[col_y].astype(str).str.replace('%', '').str.replace(',', '.').astype(float)

    # Creamos una gráfica de líneas (ideal para ver evolución por meses)
    fig = px.line(
        df, 
        x=col_x, 
        y=col_y, 
        title='Porcentaje de Encontrados por Mes - Gaveta 1',
        markers=True, # Pone puntos en cada mes
        template='plotly_white'
    )

    # Personalizar el eje Y para que siempre muestre de 0 a 100
    fig.update_layout(yaxis_range=[0, 105])

    graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    return render_template('index.html', graphJSON=graphJSON)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)