import os, sqlite3, json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "demo-secret-key")
DB_PATH = os.getenv("DB_PATH", "incidencias.db")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pendiente',
            created_at TEXT NOT NULL,
            ai_summary TEXT,
            suggested_action TEXT
        )
        """)

def classify_incident(text):
    t = text.lower()
    rules = [
        (("internet", "wifi", "wi-fi", "red", "conexión"), "Redes"),
        (("computadora", "pc", "monitor", "teclado", "mouse", "equipo", "cpu"), "Equipos"),
        (("proyector", "pantalla", "aula", "laboratorio"), "Aulas/Laboratorios"),
        (("correo", "cuenta", "contraseña", "password", "sistema", "plataforma"), "Software/Cuentas"),
    ]
    category = "Otros"
    for terms, label in rules:
        if any(term in t for term in terms):
            category = label
            break
    high_terms = ("urgente", "no funciona", "no enciende", "bloqueado", "todos", "sin acceso")
    priority = "Alta" if any(term in t for term in high_terms) else "Media"
    return category, priority


def get_ai_advice(title, description, category, priority):
    """Genera resumen y recomendación utilizando la API de Groq."""
    key = os.getenv("GROQ_API_KEY")

    if key:
        try:
            from openai import OpenAI

            client = OpenAI(
                api_key=key,
                base_url="https://api.groq.com/openai/v1"
            )

            prompt = (
                "Actúa como asistente de soporte TI universitario. "
                "Resume en una frase la incidencia y propone una acción "
                "inicial segura y breve. No afirmes que la incidencia "
                "ya fue solucionada. Devuelve exclusivamente JSON "
                "con las claves summary y action.\n"
                f"Título: {title}\n"
                f"Descripción: {description}\n"
                f"Categoría: {category}\n"
                f"Prioridad: {priority}"
            )

            response = client.chat.completions.create(
                model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )

            raw = response.choices[0].message.content or ""

            try:
                parsed = json.loads(raw)
                return parsed.get("summary", ""), parsed.get("action", "")
            except Exception:
                return raw[:400], "Revisar la incidencia y validar la recomendación antes de ejecutarla."

        except Exception as e:
            print("Error en Groq:", str(e))
            return (
                "Incidencia registrada; el servicio de IA no estuvo disponible.",
                "Revisar manualmente con el equipo de soporte."
            )

    return (
        f"Reporte de {category.lower()} con prioridad {priority.lower()}: {title}.",
        "Verificar el equipo o servicio afectado, recopilar evidencia y derivar al responsable."
    )


@app.route("/")
def index():
    with db() as conn:
        incidents = conn.execute("SELECT * FROM incidents ORDER BY id DESC").fetchall()
    return render_template("index.html", incidents=incidents)

@app.route("/new", methods=["POST"])
def new_incident():
    title = request.form.get("title","").strip()
    description = request.form.get("description","").strip()
    if not title or not description:
        flash("Completa el título y la descripción.")
        return redirect(url_for("index"))
    category, priority = classify_incident(title + " " + description)
    summary, action = get_ai_advice(title, description, category, priority)
    with db() as conn:
        conn.execute(
            "INSERT INTO incidents(title,description,category,priority,status,created_at,ai_summary,suggested_action) VALUES(?,?,?,?,?,?,?,?)",
            (title, description, category, priority, "Pendiente",
             datetime.now().strftime("%Y-%m-%d %H:%M"), summary, action)
        )
    flash("Incidencia registrada y clasificada automáticamente.")
    return redirect(url_for("index"))

@app.route("/status/<int:incident_id>", methods=["POST"])
def change_status(incident_id):
    status = request.form.get("status")
    allowed = {"Pendiente", "En atención", "Resuelto"}
    if status in allowed:
        with db() as conn:
            conn.execute("UPDATE incidents SET status=? WHERE id=?", (status, incident_id))
    return redirect(url_for("index"))

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
