from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

RESPUESTAS = {
    "1": "🛠️ Sora SPA ofrece servicios de apoyo digital, automatización básica y soluciones tecnológicas para pequeñas empresas y emprendimientos.",
    "2": "📋 Para cotizar, envíanos:\n- Nombre\n- Empresa o emprendimiento\n- Servicio requerido\n- Correo o teléfono\nUn asesor te responderá a la brevedad.",
    "3": "🕐 Nuestro horario de atención es de lunes a viernes, de 09:00 a 18:00 hrs.",
    "4": "🌐 Visítanos en soraventures.cl o escríbenos directamente por este medio y te contactamos.",
    "5": "👤 Perfecto. Tu mensaje será derivado a una persona del equipo Sora SPA. Déjanos tu nombre y consulta."
}

MENU = (
    "Hola 👋 Soy el asistente virtual de Sora SPA.\n\n"
    "¿En qué puedo ayudarte?\n\n"
    "1️⃣ Servicios disponibles\n"
    "2️⃣ Solicitar cotización\n"
    "3️⃣ Horario de atención\n"
    "4️⃣ Contacto\n"
    "5️⃣ Hablar con una persona\n\n"
    "Escribe el número de tu opción."
)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    # Compatible con frontend que envía "message" o "mensaje"
    mensaje = data.get("message") or data.get("mensaje") or ""
    mensaje = mensaje.strip().lower()

    palabras_menu = ["hola", "inicio", "menu", "menú", "ayuda", "start", "hi"]

    if mensaje in palabras_menu or mensaje == "":
        respuesta = MENU
    else:
        respuesta = RESPUESTAS.get(
            mensaje,
            "No entendí tu mensaje 😅\nEscribe 'menú' para ver las opciones disponibles."
        )

    # Compatible con frontend que espera "reply" o "respuesta"
    return jsonify({
        "reply": respuesta,
        "respuesta": respuesta
    })


if __name__ == "__main__":
    app.run(debug=True)