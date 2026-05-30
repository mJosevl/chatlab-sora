import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///sora_chatbot.sqlite")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL)
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()

class Conversacion(Base):
    __tablename__ = 'conversaciones'
    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario = Column(String(100))
    mensaje = Column(Text)
    respuesta = Column(Text)
    intencion = Column(String(50))
    fecha = Column(DateTime, default=datetime.utcnow)

class Lead(Base):
    __tablename__ = 'leads'
    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100))
    empresa = Column(String(100))
    servicio_interes = Column(String(100))
    contacto = Column(String(100))
    fecha = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)

estado_usuarios = {}

MENU = """¡Hola! Bienvenido a Sora Ventures 🚀
Somos tu aliado en tecnología y gestión para PYMES.

¿En qué puedo ayudarte hoy?
1. Chatbots para mi empresa
2. Sitio web o landing
3. Automatización de procesos
4. Software a medida
5. Servicios administrativos
6. Precios y planes
7. Hablar con un asesor"""

SUBMENU = """

¿En qué más puedo ayudarte?
1. Chatbots  2. Web  3. Automatización
4. Software  5. Administrativo  6. Precios  7. Asesor"""

INTENCIONES = {
    'saludo': ['hola', 'buenas', 'buenos', 'inicio', 'menu', 'menú', 'ayuda', 'start', 'comenzar', 'hi'],
    'chatbot': ['chatbot', 'bot', 'whatsapp', 'automatizar', 'responder', 'mensajes', 'atención automática', 'asistente', 'chat'],
    'web': ['web', 'página', 'sitio', 'landing', 'diseño', 'online', 'internet', 'página web'],
    'automatizacion': ['automatizar', 'automatización', 'proceso', 'repetitivo', 'flujo', 'workflow', 'integración'],
    'software': ['software', 'aplicación', 'app', 'sistema', 'desarrollo', 'medida', 'personalizado', 'plataforma'],
    'administrativo': ['administrativo', 'domicilio', 'tributario', 'notificaciones', 'oficina virtual', 'sii', 'documentos'],
    'precio': ['precio', 'costo', 'cuánto', 'cuanto', 'valor', 'cobran', 'tarifa', 'plan', 'planes', 'pagar'],
    'agente': ['agente', 'persona', 'humano', 'asesor', 'contacto', 'hablar', 'llamar', 'reunión', 'cotización'],
    'caso': ['caso', 'ejemplo', 'cliente', 'austral', 'experiencia', 'resultado', 'funciona'],
}

def detectar_intencion(texto):
    texto_lower = texto.lower().strip()
    if texto_lower == '1': return 'chatbot'
    if texto_lower == '2': return 'web'
    if texto_lower == '3': return 'automatizacion'
    if texto_lower == '4': return 'software'
    if texto_lower == '5': return 'administrativo'
    if texto_lower == '6': return 'precio'
    if texto_lower == '7': return 'agente'
    for intencion, palabras in INTENCIONES.items():
        for palabra in palabras:
            if palabra in texto_lower:
                return intencion
    return 'desconocido'

def generar_respuesta(intencion, usuario=None):
    if intencion == 'saludo':
        return MENU, 'saludo'

    elif intencion == 'chatbot':
        return (
            "🤖 Nuestros Chatbots para PYMES\n\n"
            "Automatizamos tu atención al cliente en WhatsApp y tu sitio web.\n\n"
            "¿Qué incluye?\n"
            "• Menú interactivo personalizado\n"
            "• Respuestas automáticas 24/7\n"
            "• Registro de consultas en base de datos\n"
            "• Integración con WhatsApp vía Twilio\n"
            "• Widget para tu sitio web\n"
            "• Entendimiento de lenguaje natural (NLP)\n\n"
            "Caso real: Austral Road SPA redujo tiempos de respuesta en un 96.7% con nuestro chatbot.\n\n"
            "Escribe 6 para ver precios o 7 para cotizar." + SUBMENU,
            'chatbot'
        )

    elif intencion == 'web':
        return (
            "🌐 Desarrollo Web y Landing Pages\n\n"
            "Creamos tu presencia digital de forma rápida y profesional.\n\n"
            "¿Qué hacemos?\n"
            "• Landing pages optimizadas para conversión\n"
            "• Sitios web corporativos\n"
            "• Integración con chatbot y formularios\n"
            "• Dominio y hosting incluido en planes\n"
            "• Diseño adaptado a tu identidad de marca\n\n"
            "Escribe 6 para ver precios o 7 para cotizar." + SUBMENU,
            'web'
        )

    elif intencion == 'automatizacion':
        return (
            "⚙️ Automatización de Procesos\n\n"
            "Eliminamos las tareas repetitivas que te quitan tiempo.\n\n"
            "Ejemplos de lo que automatizamos:\n"
            "• Respuestas automáticas por WhatsApp\n"
            "• Envío de correos y notificaciones\n"
            "• Registro de formularios en base de datos\n"
            "• Generación de reportes periódicos\n"
            "• Flujos de atención al cliente\n\n"
            "Escribe 7 para cotizar según tu caso específico." + SUBMENU,
            'automatizacion'
        )

    elif intencion == 'software':
        return (
            "💻 Software a Medida\n\n"
            "Desarrollamos soluciones exactas para tu negocio.\n\n"
            "¿Cuándo lo necesitas?\n"
            "• Tienes un proceso único que no cubre ningún software estándar\n"
            "• Necesitas integrar sistemas existentes\n"
            "• Quieres una plataforma propia para tus clientes\n\n"
            "Trabajamos con Python, Flask, bases de datos relacionales\n"
            "y despliegue en la nube.\n\n"
            "Escribe 7 para agendar una reunión de levantamiento." + SUBMENU,
            'software'
        )

    elif intencion == 'administrativo':
        return (
            "🏢 Servicios Administrativos\n\n"
            "Te ayudamos a ordenar tu empresa desde la base.\n\n"
            "Servicios disponibles:\n"
            "• Domicilio tributario para SII\n"
            "• Oficina virtual con recepción de notificaciones\n"
            "• Organización de documentos y procesos\n"
            "• Acompañamiento en trámites formales\n\n"
            "Ideal para emprendedores y PYMES que necesitan\n"
            "una dirección formal sin arrendar una oficina.\n\n"
            "Escribe 7 para consultar disponibilidad." + SUBMENU,
            'administrativo'
        )

    elif intencion == 'precio':
        return (
            "💰 Planes y Precios Sora Ventures\n\n"
            "🚀 STARTER — $59.990/mes\n"
            "   + Instalación única $99.990\n"
            "   • Chatbot WhatsApp con menú básico\n"
            "   • Hasta 500 conversaciones/mes\n"
            "   • Soporte por correo\n\n"
            "⭐ PRO — $99.990/mes\n"
            "   + Instalación única $149.990\n"
            "   • Todo Starter +\n"
            "   • NLP (entiende lenguaje natural)\n"
            "   • Widget web integrado\n"
            "   • Base de datos con historial\n"
            "   • Soporte prioritario\n\n"
            "🏢 CUSTOM — desde $199.990/mes\n"
            "   • Desarrollo completamente a medida\n"
            "   • Integraciones con sistemas existentes\n"
            "   • SLA garantizado\n\n"
            "Escribe 7 para cotizar o agendar una demo." + SUBMENU,
            'precio'
        )

    elif intencion == 'caso':
        return (
            "📊 Caso Real: Austral Road SPA\n\n"
            "Empresa de servicios técnicos automotrices en Puerto Montt.\n"
            "Cobertura: Frutillar → Carretera Austral.\n\n"
            "Situación antes:\n"
            "• Atención 100% manual por WhatsApp personal\n"
            "• Consultas sin respuesta fuera del horario laboral\n"
            "• Dependencia total de disponibilidad humana\n\n"
            "Resultados después del chatbot Sora:\n"
            "✅ 96.7% de usuarios encontró respuestas claras\n"
            "✅ 100% calificó el sistema como fácil de usar\n"
            "✅ Disponibilidad 24/7 sin intervención humana\n"
            "✅ Registro automático de todas las interacciones\n\n"
            "Escribe 7 para replicar esto en tu empresa." + SUBMENU,
            'caso'
        )

    elif intencion == 'agente':
        if usuario:
            estado_usuarios[usuario] = 'esperando_nombre'
        return (
            "Perfecto, con gusto te contactamos.\n"
            "¿Cuál es tu nombre?",
            'agente'
        )

    else:
        return (
            "No entendí bien tu consulta. Puedes escribir en lenguaje natural\n"
            "o elegir una opción:\n\n"
            "1. Chatbots  2. Web  3. Automatización\n"
            "4. Software  5. Administrativo  6. Precios  7. Asesor",
            'desconocido'
        )

def procesar_mensaje(texto, usuario='web', session_id='web'):
    if estado_usuarios.get(session_id) == 'esperando_nombre':
        nombre = texto.strip()
        estado_usuarios[session_id] = {'estado': 'esperando_empresa', 'nombre': nombre}
        return f"Gracias {nombre}. ¿En qué empresa o emprendimiento trabajas?", 'nombre_lead'

    if isinstance(estado_usuarios.get(session_id), dict):
        datos = estado_usuarios[session_id]
        if datos.get('estado') == 'esperando_empresa':
            empresa = texto.strip()
            nombre = datos.get('nombre', '')
            estado_usuarios[session_id] = {'estado': 'esperando_servicio', 'nombre': nombre, 'empresa': empresa}
            return (
                f"Excelente, {nombre} de {empresa}.\n"
                "¿Qué servicio te interesa más?\n"
                "1. Chatbot  2. Web  3. Automatización\n"
                "4. Software  5. Administrativo  6. Otro",
                'empresa_lead'
            )
        if datos.get('estado') == 'esperando_servicio':
            servicio = texto.strip()
            nombre = datos.get('nombre', '')
            empresa = datos.get('empresa', '')
            nuevo_lead = Lead(nombre=nombre, empresa=empresa, servicio_interes=servicio, contacto=session_id)
            try:
                session.add(nuevo_lead)
                session.commit()
            except:
                session.rollback()
            estado_usuarios.pop(session_id)
            return (
                f"Perfecto. Un asesor de Sora Ventures se contactará contigo pronto, {nombre}.\n\n"
                "También puedes escribirnos directamente:\n"
                "📧 oficina@soraventures.cl\n"
                "📱 WhatsApp: +56 9 5808 4231" + SUBMENU,
                'lead_completo'
            )

    intencion = detectar_intencion(texto)
    return generar_respuesta(intencion, usuario)

@app.route("/chat-web", methods=['POST'])
def chat_web():
    try:
        data = request.get_json()
        incoming_msg = data.get('message', '').strip()
        session_id = data.get('session_id', 'web')

        respuesta_texto, intencion = procesar_mensaje(incoming_msg, session_id, session_id)

        nueva_conv = Conversacion(
            usuario=session_id,
            mensaje=incoming_msg,
            respuesta=respuesta_texto,
            intencion=intencion
        )
        try:
            session.add(nueva_conv)
            session.commit()
        except:
            session.rollback()

        return jsonify({'response': respuesta_texto})

    except Exception as e:
        print("Error:", e)
        return jsonify({'response': 'Error de conexión. Intenta nuevamente.'}), 500

@app.route("/leads", methods=['GET'])
def ver_leads():
    try:
        leads = session.query(Lead).order_by(Lead.fecha.desc()).limit(50).all()
        resultado = [{'nombre': l.nombre, 'empresa': l.empresa, 'servicio': l.servicio_interes, 'fecha': str(l.fecha)} for l in leads]
        return jsonify(resultado)
    except:
        return jsonify([])

@app.route("/stats", methods=['GET'])
def stats():
    try:
        from sqlalchemy import func
        stats = session.query(Conversacion.intencion, func.count(Conversacion.id)).group_by(Conversacion.intencion).all()
        return jsonify({s[0]: s[1] for s in stats})
    except:
        return jsonify({})

@app.route("/")
def index():
    return "Chatbot Sora Ventures v1.0 activo ✅"

if __name__ == "__main__":
    app.run(port=5000, debug=True)
