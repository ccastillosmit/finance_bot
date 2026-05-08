import os
import re
from datetime import datetime
import telebot
from sheets import registrar_movimiento

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ALLOWED_USER_ID = int(os.environ.get("ALLOWED_USER_ID", 0))

bot = telebot.TeleBot(BOT_TOKEN)

CATEGORIAS_GASTOS = {
    "Vivienda y Servicios": [
        "alquiler", "expensa", "expensas", "electricidad", "luz", "gas", "agua",
        "internet", "wifi", "limpieza", "reparacion", "reparaciones", "pintura",
        "plomero", "electricista", "sereno", "consorcio"
    ],
    "Salud y Bienestar": [
        "farmacia", "medicamento", "medico", "médico", "doctor", "dentista",
        "odontologo", "odontólogo", "gimnasio", "gym", "psicologo", "psicólogo",
        "optica", "óptica", "lentes", "analisis", "análisis", "laboratorio",
        "prepaga", "obra social", "turno", "consulta", "fisio", "fisioterapia"
    ],
    "Viajes y Experiencias": [
        "vuelo", "avion", "avión", "hotel", "alojamiento", "airbnb", "hostel",
        "restaurante", "resto", "bar", "cine", "teatro", "show", "recital",
        "turismo", "excursion", "excursión", "paseo", "viaje", "trip",
        "entrada", "ticket", "museo"
    ],
    "Transporte y Auto": [
        "nafta", "combustible", "estacionamiento", "parking", "peaje",
        "uber", "cabify", "taxi", "remis", "mecanico", "mecánico", "service",
        "seguro", "patente", "auto", "taller", "neumatico", "neumático",
        "colectivo", "bus", "sube", "tren", "subte"
    ],
    "Financiero y Deudas": [
        "tarjeta", "credito", "crédito", "cuota", "prestamo", "préstamo",
        "impuesto", "impuestos", "ingresos brutos", "monotributo", "afip",
        "transferencia", "seguro de vida", "ahorro", "inversion", "inversión"
    ],
    "Consumo Personal": [
        "supermercado", "super", "verduleria", "verdulería", "carniceria", "carnicería",
        "panaderia", "panadería", "almacen", "almacén", "ropa", "zapatillas",
        "calzado", "electro", "electronica", "electrónica", "celular", "computadora",
        "delivery", "pedidosya", "rappi", "spotify", "netflix", "disney",
        "suscripcion", "suscripción", "libreria", "librería", "mascota",
        "veterinaria", "veterinario", "compras", "mercadolibre", "amazon",
        "cafe", "café", "kiosco", "quiosco"
    ]
}

SUBCATEGORIAS_GASTOS = {
    "Vivienda y Servicios": {
        "alquiler": "Alquiler", "expensa": "Expensas", "expensas": "Expensas",
        "electricidad": "Electricidad", "luz": "Electricidad", "gas": "Gas",
        "agua": "Agua", "internet": "Internet", "wifi": "Internet",
        "limpieza": "Limpieza", "reparacion": "Reparaciones", "reparaciones": "Reparaciones",
        "pintura": "Reparaciones", "plomero": "Reparaciones", "electricista": "Reparaciones",
        "sereno": "Expensas", "consorcio": "Expensas"
    },
    "Salud y Bienestar": {
        "farmacia": "Farmacia", "medicamento": "Farmacia", "medico": "Médico",
        "médico": "Médico", "doctor": "Médico", "dentista": "Dentista",
        "odontologo": "Dentista", "odontólogo": "Dentista", "gimnasio": "Gimnasio",
        "gym": "Gimnasio", "psicologo": "Psicología", "psicólogo": "Psicología",
        "optica": "Óptica", "óptica": "Óptica", "lentes": "Óptica",
        "analisis": "Médico", "análisis": "Médico", "laboratorio": "Médico",
        "prepaga": "Prepaga/Obra Social", "obra social": "Prepaga/Obra Social",
        "turno": "Médico", "consulta": "Médico", "fisio": "Fisioterapia",
        "fisioterapia": "Fisioterapia"
    },
    "Viajes y Experiencias": {
        "vuelo": "Vuelos", "avion": "Vuelos", "avión": "Vuelos",
        "hotel": "Alojamiento", "alojamiento": "Alojamiento", "airbnb": "Alojamiento",
        "hostel": "Alojamiento", "restaurante": "Restaurante", "resto": "Restaurante",
        "bar": "Bar", "cine": "Entretenimiento", "teatro": "Entretenimiento",
        "show": "Entretenimiento", "recital": "Entretenimiento",
        "turismo": "Turismo", "excursion": "Turismo", "excursión": "Turismo",
        "paseo": "Turismo", "viaje": "Turismo", "trip": "Turismo",
        "entrada": "Entretenimiento", "ticket": "Entretenimiento", "museo": "Entretenimiento"
    },
    "Transporte y Auto": {
        "nafta": "Nafta", "combustible": "Nafta", "estacionamiento": "Estacionamiento",
        "parking": "Estacionamiento", "peaje": "Peaje", "uber": "Uber/Taxi/Remis",
        "cabify": "Uber/Taxi/Remis", "taxi": "Uber/Taxi/Remis", "remis": "Uber/Taxi/Remis",
        "mecanico": "Mecánico/Service", "mecánico": "Mecánico/Service", "service": "Mecánico/Service",
        "seguro": "Seguro Auto", "patente": "Patente", "taller": "Mecánico/Service",
        "neumatico": "Mecánico/Service", "neumático": "Mecánico/Service",
        "colectivo": "Transporte Público", "bus": "Transporte Público",
        "sube": "Transporte Público", "tren": "Transporte Público", "subte": "Transporte Público"
    },
    "Financiero y Deudas": {
        "tarjeta": "Tarjeta de Crédito", "credito": "Tarjeta de Crédito",
        "crédito": "Tarjeta de Crédito", "cuota": "Cuota Préstamo",
        "prestamo": "Cuota Préstamo", "préstamo": "Cuota Préstamo",
        "impuesto": "Impuestos", "impuestos": "Impuestos",
        "ingresos brutos": "Impuestos", "monotributo": "Impuestos", "afip": "Impuestos",
        "transferencia": "Transferencia", "seguro de vida": "Seguro",
        "ahorro": "Ahorro/Inversión", "inversion": "Ahorro/Inversión", "inversión": "Ahorro/Inversión"
    },
    "Consumo Personal": {
        "supermercado": "Supermercado", "super": "Supermercado",
        "verduleria": "Verdulería", "verdulería": "Verdulería",
        "carniceria": "Carnicería", "carnicería": "Carnicería",
        "panaderia": "Panadería", "panadería": "Panadería",
        "almacen": "Almacén", "almacén": "Almacén",
        "ropa": "Ropa", "zapatillas": "Ropa", "calzado": "Ropa",
        "electro": "Electrónica", "electronica": "Electrónica", "electrónica": "Electrónica",
        "celular": "Electrónica", "computadora": "Electrónica",
        "delivery": "Delivery", "pedidosya": "Delivery", "rappi": "Delivery",
        "spotify": "Suscripciones", "netflix": "Suscripciones", "disney": "Suscripciones",
        "suscripcion": "Suscripciones", "suscripción": "Suscripciones",
        "libreria": "Librería", "librería": "Librería",
        "mascota": "Mascotas", "veterinaria": "Mascotas", "veterinario": "Mascotas",
        "compras": "Compras Generales", "mercadolibre": "Compras Generales", "amazon": "Compras Generales",
        "cafe": "Cafetería", "café": "Cafetería", "kiosco": "Kiosco", "quiosco": "Kiosco"
    }
}

CATEGORIAS_INGRESOS = {
    "sueldo": "Sueldo",
    "salario": "Sueldo",
    "freelance": "Freelance",
    "trabajo": "Freelance",
    "venta": "Venta",
    "reintegro": "Reintegro",
    "devolucion": "Reintegro",
    "devolución": "Reintegro",
    "bono": "Bono",
    "aguinaldo": "Aguinaldo",
    "alquiler": "Alquiler Cobrado",
    "dividendo": "Dividendos",
    "otro": "Otro",
}

def clasificar_gasto(descripcion):
    desc = descripcion.lower()
    for categoria, keywords in CATEGORIAS_GASTOS.items():
        for kw in keywords:
            if kw in desc:
                subcategoria = SUBCATEGORIAS_GASTOS[categoria].get(kw, "General")
                return categoria, subcategoria
    return "Consumo Personal", "General"

def clasificar_ingreso(descripcion):
    desc = descripcion.lower()
    for kw, subcategoria in CATEGORIAS_INGRESOS.items():
        if kw in desc:
            return subcategoria
    return "Otro"

def parsear_mensaje(texto):
    texto = texto.strip()
    es_ingreso = texto.startswith("+")
    if es_ingreso:
        texto = texto[1:].strip()

    # Busca número al final o en el medio
    match = re.search(r'(\d[\d.,]*)\s*$', texto)
    if not match:
        return None

    monto_str = match.group(1).replace(".", "").replace(",", ".")
    try:
        monto = float(monto_str)
    except ValueError:
        return None

    descripcion = texto[:match.start()].strip()
    if not descripcion:
        return None

    return {
        "descripcion": descripcion,
        "monto": monto,
        "es_ingreso": es_ingreso
    }

@bot.message_handler(func=lambda m: True)
def handle_message(message):
    if ALLOWED_USER_ID and message.from_user.id != ALLOWED_USER_ID:
        bot.reply_to(message, "⛔ No autorizado.")
        return

    texto = message.text.strip()

    resultado = parsear_mensaje(texto)
    if not resultado:
        bot.reply_to(message, (
            "No entendí el mensaje. Usá el formato:\n"
            "• Gasto: `farmacia 3500`\n"
            "• Ingreso: `+sueldo 500000`"
        ), parse_mode="Markdown")
        return

    fecha = datetime.now().strftime("%d/%m/%Y")
    hora = datetime.now().strftime("%H:%M")

    if resultado["es_ingreso"]:
        subcategoria = clasificar_ingreso(resultado["descripcion"])
        fila = [fecha, hora, resultado["descripcion"], resultado["monto"], "Ingreso", subcategoria]
        emoji = "💰"
        detalle = f"*Ingreso* registrado\n📂 {subcategoria}"
    else:
        categoria, subcategoria = clasificar_gasto(resultado["descripcion"])
        fila = [fecha, hora, resultado["descripcion"], resultado["monto"], categoria, subcategoria]
        emoji = "✅"
        detalle = f"📂 {categoria}\n📌 {subcategoria}"

    try:
        registrar_movimiento(fila, resultado["es_ingreso"])
        bot.reply_to(message, (
            f"{emoji} *{resultado['descripcion'].capitalize()}* — ${resultado['monto']:,.0f}\n"
            f"{detalle}\n"
            f"🕐 {fecha} {hora}"
        ), parse_mode="Markdown")
    except Exception as e:
        import traceback
        error_detalle = traceback.format_exc()
        print(f"ERROR COMPLETO:\n{error_detalle}", flush=True)
        bot.reply_to(message, f"❌ Error al guardar:\n`{error_detalle[-500:]}`", parse_mode="Markdown")

if __name__ == "__main__":
    print("Bot corriendo...")
    bot.infinity_polling()
