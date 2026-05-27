import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ── BASE DE DATOS ──────────────────────────────────────────────────────────────
# Usa PostgreSQL en producción (Render), SQLite en local
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///sora_chat.sqlite")

# Render usa "postgres://" pero SQLAlchemy requiere "postgresql://"
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL)
Base = declarative_base()
Session = sessionmaker(bind=engine)

class Conversacion(Base):
    __tablename__ = 'conversaciones'
    id        = Column(Integer, primary_key=True, autoincrement=True)
    sesion_id = Column(String(64))           # identifica al usuario en la sesión
    canal     = Column(String(20))           # 'web' | 'whatsapp'
    mensaje   = Column(Text)
    respuesta = Column(Text)
    intencion = Column(String(50))           # qué opción eligió
    fecha     = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)

# ── CONTENIDO ─────────────────────────────────────────────────────────────────
MENU = (
    "Hola 👋 Soy el asistente virtual de Sora SPA.\n\n"
    "¿En qué puedo ayudarte?\n\n"
    "1️⃣ Servicios disponibles\n"
    "2️⃣ Solicitar cotización\n"
    "3️⃣ Horario de atención\n"
    "4️⃣ Contacto\n"
    "5️⃣ Hablar con una persona"
)

RESPUESTAS = {
    "servicios": (
        "🛠️ Sora SPA ofrece:\n"
        "• Apoyo digital para emprendimientos\n"
        "• Automatización de procesos básicos\n"
        "• Desarrollo de chatbots y soluciones web\n"
        "• Consultoría tecnológica para PYMES\n\n"
        "¿Quieres cotizar alguno? Escribe 'cotización'."
    ),
    "cotizacion": (
        "📋 Para cotizar, envíanos:\n"
        "• Tu nombre\n"
        "• Empresa o emprendimiento\n"
        "• Servicio requerido\n"
        "• Correo o teléfono\n\n"
        "Un asesor te responderá a la brevedad."
    ),
    "horario": (
        "🕐 Atención: lunes a viernes, 09:00 – 18:00 hrs.\n"
        "Fuera de horario, déjanos tu consulta y te respondemos el próximo día hábil."
    ),
    "contacto": (
        "🌐 soraventures.cl\n"
        "📧 contacto@soraventures.cl\n\n"
        "También puedes escribirnos por este chat y te contactamos."
    ),
    "agente": (
        "👤 Entendido. Tu mensaje será derivado a una persona del equipo Sora SPA.\n"
        "Déjanos tu nombre y consulta y te respondemos pronto."
    ),
}

# ── NLP SIMPLE — palabras clave por intención ─────────────────────────────────
INTENCIONES = {
    "servicios":  ["1", "servicio", "servicios", "ofrecen", "hacen", "qué hacen",
                   "ayudan", "soluciones", "tecnología"],
    "cotizacion": ["2", "cotiza", "cotización", "precio", "costo", "cuánto",
                   "valor", "presupuesto", "contratar"],
    "horario":    ["3", "horario", "hora", "atienden", "abierto", "cuando",
                   "días", "trabajan"],
    "contacto":   ["4", "contacto", "contactar", "correo", "email", "web",
                   "sitio", "página", "redes"],
    "agente":     ["5", "agente", "persona", "humano", "hablar", "asesor",
                   "ejecutivo", "alguien"],
}

PALABRAS_MENU = ["hola", "inicio", "menu", "menú", "ayuda", "start", "hi",
                 "buenas", "buenos", "hey", "saludos"]

def detectar_intencion(texto):
    texto = texto.lower().strip()
    if not texto or any(p in texto for p in PALABRAS_MENU):
        return "menu"
    for intencion, palabras in INTENCIONES.items():
        for palabra in palabras:
            if palabra in texto:
                return intencion
    return "desconocido"

def procesar(mensaje):
    intencion = detectar_intencion(mensaje)
    if intencion == "menu":
        return MENU, "menu"
    if intencion == "desconocido":
        return (
            "No entendí tu mensaje 😅\n"
            "Puedes escribir: servicios, cotización, horario, contacto, o agente.\n"
            "O escribe 'menú' para ver las opciones.",
            "desconocido"
        )
    return RESPUESTAS[intencion], intencion

# ── ENDPOINTS ─────────────────────────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    """Endpoint principal — usado por el frontend web."""
    try:
        data = request.get_json(silent=True) or {}
        mensaje = (data.get("message") or data.get("mensaje") or "").strip()
        sesion  = data.get("session_id", "anonimo")

        respuesta, intencion = procesar(mensaje)

        db = Session()
        db.add(Conversacion(
            sesion_id=sesion, canal="web",
            mensaje=mensaje, respuesta=respuesta, intencion=intencion
        ))
        db.commit()
        db.close()

        return jsonify({"reply": respuesta, "respuesta": respuesta, "intencion": intencion})

    except SQLAlchemyError as e:
        print("DB error:", e)
        return jsonify({"reply": "Error interno. Intenta nuevamente."}), 500
    except Exception as e:
        print("Error:", e)
        return jsonify({"reply": "Error inesperado."}), 500

@app.route("/historial", methods=["GET"])
def historial():
    """Devuelve las últimas 50 conversaciones — útil para monitoreo."""
    try:
        db = Session()
        rows = db.query(Conversacion).order_by(Conversacion.fecha.desc()).limit(50).all()
        db.close()
        return jsonify([{
            "id": r.id,
            "sesion": r.sesion_id,
            "canal": r.canal,
            "mensaje": r.mensaje,
            "intencion": r.intencion,
            "fecha": r.fecha.isoformat()
        } for r in rows])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/stats", methods=["GET"])
def stats():
    """Resumen de intenciones para análisis."""
    try:
        db = Session()
        rows = db.query(Conversacion).all()
        db.close()
        conteo = {}
        for r in rows:
            conteo[r.intencion] = conteo.get(r.intencion, 0) + 1
        return jsonify({"total": len(rows), "por_intencion": conteo})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/health")
def health():
    return jsonify({"status": "ok", "version": "2.0"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
