import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
import plotly.express as px
import plotly.utils
import json
from flask import Flask, render_template

app = Flask(__name__)

def obtener_datos_google_sheets():
    # Configurar credenciales
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
    client = gspread.authorize(creds)

    # Abrir el archivo por su nombre o ID
    # En tu Drive tienes archivos como "Registro de inventario"  o "Registro de pregunta" 
    sheet = client.open("Registro de inventario").sheet1 
    
    # Convertir a DataFrame de Pandas
    data = sheet.get_all_records()
    return pd.DataFrame(data)

@app.route('/')
def index():
    df = obtener_datos_google_sheets()

    # Ejemplo: Crear una gráfica de barras usando la columna 'Herramienta' y 'Cantidad' 
    fig = px.bar(df, x='Herramienta', y='Cantidad', title='Inventario de Herramientas')

    graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    return render_template('index.html', graphJSON=graphJSON)