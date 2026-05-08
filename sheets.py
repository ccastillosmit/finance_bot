import os
import json
import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

SPREADSHEET_ID = os.environ.get("SPREADSHEET_ID")
GOOGLE_CREDENTIALS = os.environ.get("GOOGLE_CREDENTIALS")  # JSON como string

def get_client():
    creds_dict = json.loads(GOOGLE_CREDENTIALS)
    creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    return gspread.authorize(creds)

def get_or_create_sheet(spreadsheet, nombre):
    try:
        return spreadsheet.worksheet(nombre)
    except gspread.exceptions.WorksheetNotFound:
        sheet = spreadsheet.add_worksheet(title=nombre, rows=1000, cols=10)
        if nombre == "Gastos":
            sheet.append_row(["Fecha", "Hora", "Descripción", "Monto", "Categoría", "Subcategoría"])
        elif nombre == "Ingresos":
            sheet.append_row(["Fecha", "Hora", "Descripción", "Monto", "Tipo", "Subcategoría"])
        # Formato encabezados
        sheet.format("A1:F1", {
            "backgroundColor": {"red": 0.2, "green": 0.2, "blue": 0.2},
            "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}}
        })
        return sheet

def registrar_movimiento(fila, es_ingreso=False):
    client = get_client()
    spreadsheet = client.open_by_key(SPREADSHEET_ID)
    nombre_hoja = "Ingresos" if es_ingreso else "Gastos"
    sheet = get_or_create_sheet(spreadsheet, nombre_hoja)
    sheet.append_row(fila)
