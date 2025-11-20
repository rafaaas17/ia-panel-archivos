from fasthtml.common import *
from fastlite import *
from pathlib import Path
from datetime import datetime
from hashlib import sha256
from uuid import uuid4
from starlette.datastructures import UploadFile
from starlette.responses import FileResponse, RedirectResponse, Response

# =========================
# CONFIGURACIÓN BÁSICA
# =========================

BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

DB_PATH = BASE_DIR / "data.db"

# Estilos personalizados (más vivos + animaciones)
custom_css = """
:root {
  color-scheme: dark;
  --bg-page: #020617;
  --bg-card: #020617;
  --bg-card-soft: #02081f;
  --border-soft: #1f2937;
  --accent: #0ea5e9;
  --accent-soft: #22c55e;
  --accent-alt: #6366f1;
}

/* Fondo a pantalla completa */
html, body {
  height: 100%;
  margin: 0;
  background: radial-gradient(circle at top, #0b1120 0, #020617 45%, #020617 100%);
}

/* Layout general */
main.main-layout {
  max-width: 1024px;
  margin: 0 auto;
  padding: 3rem 1.25rem 4rem;
  min-height: 100vh; /* siempre ocupa todo el alto */
}

/* Contenedor para archivos - ancho completo */
.files-container {
  width: 100vw;
  margin-left: calc(-50vw + 50%);
  padding: 3rem 3rem;
  margin-top: 2rem;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.files-container > * {
  width: 100%;
  max-width: 1400px;
}

/* Animación de entrada */
@keyframes fadeSlideUp {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Encabezados */
.page-header {
  margin-bottom: 2.5rem;
  text-align: center;
  animation: fadeSlideUp 0.4s ease-out;
}
.page-header h1 {
  margin-bottom: 0.25rem;
}
.page-header p {
  opacity: 0.9;
}

/* Tarjetas generales (panel, secciones, etc.) */
.card {
  background: linear-gradient(145deg, #020617, #02081f);
  border-radius: 16px;
  padding: 1.75rem 1.9rem;
  box-shadow: 0 20px 45px rgba(15,23,42,0.85);
  border: 1px solid rgba(148,163,184,0.15);
  animation: fadeSlideUp 0.4s ease-out;
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}
.card:hover {
  transform: translateY(-3px);
  box-shadow: 0 26px 55px rgba(15,23,42,0.95);
  border-color: rgba(56,189,248,0.35);
}

/* Tarjetas SOLO para login / registro */
.card-auth {
  max-width: 600px;       /* más angosto que el panel, pero cómodo */
  margin: 0 auto;         /* centrado horizontal */
  min-height: 430px;      /* algo más largo */
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 1.1rem;
}

/* Espaciado de campos solo en auth */
.card-auth label {
  margin-bottom: 0.35rem;
}
.card-auth input {
  margin-bottom: 0.9rem !important;
}

/* Botones pequeños y ancho completo solo en auth */
.card-auth button.small,
.card-auth a.small {
  font-size: 0.85rem;
  padding: 0.55rem 1rem;
  width: 100%;
  text-align: center;
}

/* Grids */
.grid-1 {
  display: grid;
  gap: 1.5rem;
}
.grid-2 {
  display: grid;
  gap: 1.5rem;
}
@media (min-width: 900px) {
  .grid-2 {
    grid-template-columns: 1.1fr 0.9fr;
  }
}

/* Fila del botón en registro */
.btn-row {
  display: flex;
  flex-direction: column;
  align-items: stretch !important;
  gap: 0.7rem;
}

/* Botones y enlaces tipo botón */
button,
a.primary,
a.secondary,
a.contrast {
  border-radius: 999px !important;
  transition: background 0.18s ease, transform 0.12s ease, box-shadow 0.12s ease;
  color: #f9fafb !important;  /* texto siempre claro */
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 2.5rem;
}
button:hover,
a.primary:hover,
a.secondary:hover,
a.contrast:hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 26px rgba(15,23,42,0.9);
}

/* Tamaño pequeño por defecto */
button.small,
a.small {
  font-size: 0.85rem;
  padding: 0.5rem 1rem;
  min-height: 2.4rem;
}

/* Colores de botones */
button.primary,
a.primary {
  background: linear-gradient(135deg, var(--accent), var(--accent-alt));
  border-color: transparent;
}
button.primary:hover,
a.primary:hover {
  background: linear-gradient(135deg, #38bdf8, #818cf8);
}
button.secondary,
a.secondary {
  background: rgba(15,23,42,0.9);
  border-color: rgba(148,163,184,0.6);
}
button.secondary:hover,
a.secondary:hover {
  background: rgba(15,23,42,1);
}
button.contrast,
a.contrast {
  background: rgba(248,113,113,0.15);
  border-color: rgba(248,113,113,0.65);
}
button.contrast:hover,
a.contrast:hover {
  background: rgba(248,113,113,0.25);
}

/* Top bar del panel */
.top-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.8rem;
  animation: fadeSlideUp 0.4s ease-out;
}
.top-bar h1 {
  margin: 0;
}

/* Grupos de archivos */
.file-group {
  margin-top: 1.4rem;
}
.file-group-title {
  font-size: 1.05rem;
  font-weight: 600;
  margin-bottom: 0.6rem;
  color: #e5e7eb;
  display: flex;
  align-items: center;
  gap: 0.4rem;
}
.file-group-title span.badge {
  font-size: 0.7rem;
  padding: 0.1rem 0.55rem;
  border-radius: 999px;
  border: 1px solid rgba(148,163,184,0.6);
  color: #cbd5f5;
}

.file-list {
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
}

.file-card {
  background: var(--bg-card);
  border-radius: 12px;
  padding: 1.2rem 1.4rem;
  border: 1px solid rgba(148,163,184,0.25);
  transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s;
  display: flex;
  flex-direction: column;
}
.file-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 14px 30px rgba(15,23,42,0.9);
  border-color: rgba(56,189,248,0.45);
}
.file-card h3 {
  margin-top: 0;
  margin-bottom: 0.35rem;
  font-size: 1rem;
  font-weight: 600;
  color: #e5e7eb;
}
.file-meta {
  font-size: 0.85rem;
  opacity: 0.85;
}

/* Botones de acciones en archivos:
   - todos mismo tamaño fijo
   - texto centrado verticalmente */
.file-actions {
  display: flex;
  gap: 0.45rem;
  margin-top: 0.7rem;
  flex-grow: 1;
}
.file-actions > * {
  flex: 1 1 0;
  min-height: 0;
}
.file-actions button,
.file-actions a {
  width: 100%;
  text-align: center;
  justify-content: center;
  align-items: center;
  font-size: 0.75rem !important;
  padding: 0.4rem 0.6rem !important;
  min-height: 2.2rem !important;
  max-height: 2.2rem !important;
  line-height: 1.4 !important;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Secciones del panel */
.panel-section {
  margin-bottom: 2rem;
}

/* Sección de archivos sin contenedor */
.panel-section.files-full-width {
  background: none;
  border: none;
  box-shadow: none;
  padding: 0;
}

/* Mensaje de error */
.msg-error {
  color: #fecaca;
  margin-top: 1rem;
}

/* iFrame de previsualización */
.preview-frame {
  width: 100%;
  height: 80vh;
  border-radius: 12px;
  border: 1px solid rgba(148,163,184,0.35);
  background: #020617;
}
"""

app, rt = fast_app(hdrs=[Style(custom_css)])


# =========================
# BASE DE DATOS
# =========================

db = database(DB_PATH)

class Student:
    id: int
    name: str
    email: str
    password_hash: str
    created_at: str

students = db.create(Student, transform=True)

class File:
    id: int
    student_id: int
    original_name: str
    stored_name: str
    mime_type: str
    size: int
    uploaded_at: str

files = db.create(File, transform=True)


# =========================
# HELPERS
# =========================

def hash_password(password: str) -> str:
    return sha256(password.encode("utf-8")).hexdigest()

def page(title: str, *children):
    return Titled(title, Main(*[c for c in children if c is not None], cls="main-layout"))

def get_current_student(session):
    sid = session.get("user_id")
    if not sid:
        return None
    try:
        return students[sid]
    except Exception:
        return None

def format_size(num: int) -> str:
    step = 1024.0
    for unit in ("bytes", "KB", "MB", "GB"):
        if num < step or unit == "GB":
            if unit == "bytes":
                return f"{num} {unit}"
            return f"{num / step:.1f} {unit}"
        num /= step

def format_datetime(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%d/%m/%Y %H:%M")
    except Exception:
        return iso_str

def is_pdf(f) -> bool:
    mime = (f.mime_type or "").lower()
    return mime.startswith("application/pdf") or f.original_name.lower().endswith(".pdf")

def is_image(f) -> bool:
    mime = (f.mime_type or "").lower()
    return mime.startswith("image/")

def is_office(f) -> bool:
    name = f.original_name.lower()
    mime = (f.mime_type or "").lower()
    office_exts = (".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx")
    office_mimes = (
        "application/msword",
        "application/vnd.openxmlformats-officedocument",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-powerpoint",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    )
    return name.endswith(office_exts) or any(mime.startswith(m) for m in office_mimes)


# =========================
# VISTAS AUTENTICACIÓN
# =========================

def render_login(session, msg=None):
    return page(
        "Iniciar sesión - Sistema de archivos",
        Div(cls="page-header")(
            H1("Sistema de archivos - Alumnos"),
            P("Inicia sesión para acceder a tu panel y gestionar tus archivos académicos."),
        ),
        Div(cls="grid-1")(
            Section(cls="card card-auth")(
                H2("Iniciar sesión"),
                Form(method="post", action="/login")(
                    Label("Email", Input(type="email", name="email", required=True)),
                    Label("Contraseña", Input(type="password", name="password", required=True)),
                    Div(style="margin-top:0.9rem;")(
                        Button("Entrar", type="submit", cls="primary small"),
                    ),
                ),
                P("¿Aún no tienes cuenta? ", A("Crear cuenta", href="/register")),
            ),
        ),
        P(msg, cls="msg-error") if msg else None,
    )

def render_register(session, msg=None):
    return page(
        "Registrarse - Sistema de archivos",
        Div(cls="page-header")(
            H1("Sistema de archivos - Alumnos"),
            P("Crea tu cuenta para subir, previsualizar y gestionar tus archivos académicos."),
        ),
        Div(cls="grid-1")(
            Section(cls="card card-auth")(
                H2("Registrarse"),
                Form(method="post", action="/register")(
                    Label("Nombre completo", Input(name="name", required=True,
                        placeholder="Ej. Rafael Alarcón Romero")),
                    Label("Email institucional", Input(type="email", name="email", required=True,
                        placeholder="tucodigo@urp.edu.pe")),
                    Label("Contraseña", Input(type="password", name="password", required=True,
                        minlength="4", placeholder="Mínimo 4 caracteres")),
                    Div(cls="btn-row")(
                        Button("Crear cuenta", type="submit", cls="primary small"),
                    ),
                ),
                P("¿Ya tienes cuenta? ", A("Inicia sesión", href="/login")),
            ),
        ),
        P(msg, cls="msg-error") if msg else None,
    )


# / → siempre redirige a login o panel
@rt("/")
def get(session):
    if session.get("user_id"):
        return RedirectResponse("/panel", status_code=303)
    return RedirectResponse("/login", status_code=303)

# GET /login
@rt("/login")
def get(session, msg: str = None):
    return render_login(session, msg)

# POST /login
@rt("/login")
def post(session, email: str, password: str):
    rows = students("email=?", (email.strip().lower(),))
    if not rows:
        return render_login(session, "No existe una cuenta con ese email.")

    student = rows[0]
    if student.password_hash != hash_password(password):
        return render_login(session, "Contraseña incorrecta.")

    session["user_id"] = student.id
    session["user_name"] = student.name
    return RedirectResponse("/panel", status_code=303)

# GET /register
@rt("/register")
def get(session, msg: str = None):
    return render_register(session, msg)

# POST /register
@rt("/register")
def post(session, name: str, email: str, password: str):
    existing = students("email=?", (email.strip().lower(),))
    if existing:
        return render_register(session, "Ya existe un alumno registrado con ese email.")

    now = datetime.now().isoformat(timespec="seconds")
    student = students.insert(
        name=name.strip(),
        email=email.strip().lower(),
        password_hash=hash_password(password),
        created_at=now,
    )

    session["user_id"] = student.id
    session["user_name"] = student.name
    return RedirectResponse("/panel", status_code=303)

# POST /logout
@rt("/logout")
def post(session):
    session.clear()
    return RedirectResponse("/login", status_code=303)


# =========================
# PANEL Y ARCHIVOS
# =========================

@rt("/panel")
def get(session):
    student = get_current_student(session)
    if not student:
        return RedirectResponse("/login", status_code=303)

    files_list = files("student_id=?", (student.id,))

    pdf_files = []
    image_files = []
    office_files = []
    other_files = []

    for f in files_list:
        if is_pdf(f):
            pdf_files.append(f)
        elif is_image(f):
            image_files.append(f)
        elif is_office(f):
            office_files.append(f)
        else:
            other_files.append(f)

    def make_card(f, preview=False):
        actions = [
            A("Descargar", href=f"/archivo/{f.id}/descargar", cls="primary outline small"),
            Form(
                method="post",
                action=f"/archivo/{f.id}/eliminar",
                style="display:inline",
            )(
                Button("Eliminar", type="submit", cls="contrast outline small"),
            ),
        ]
        if preview:
            actions.insert(
                0,
                A("Vista previa", href=f"/archivo/{f.id}/preview", cls="secondary outline small")
            )

        return Div(cls="file-card")(
            H3(f.original_name),
            P(cls="file-meta")(
                Span(f"Tamaño: {format_size(f.size)}"), Br(),
                Span(f"Subido: {format_datetime(f.uploaded_at)}"),
            ),
            Div(cls="file-actions")(*actions),
        )

    groups = []

    if pdf_files:
        groups.append(
            Div(cls="file-group")(
                Div(cls="file-group-title")(
                    Span("Documentos PDF"),
                    Span("PDF", cls="badge"),
                ),
                Div(cls="file-list")(*[make_card(f, preview=True) for f in pdf_files]),
            )
        )

    if image_files:
        groups.append(
            Div(cls="file-group")(
                Div(cls="file-group-title")(
                    Span("Imágenes"),
                    Span("IMG", cls="badge"),
                ),
                Div(cls="file-list")(*[make_card(f, preview=True) for f in image_files]),
            )
        )

    if office_files:
        groups.append(
            Div(cls="file-group")(
                Div(cls="file-group-title")(
                    Span("Documentos Office (Word, Excel, PowerPoint)"),
                    Span("DOC/XLS/PPT", cls="badge"),
                ),
                Div(cls="file-list")(*[make_card(f, preview=False) for f in office_files]),
            )
        )

    if other_files:
        groups.append(
            Div(cls="file-group")(
                Div(cls="file-group-title")(
                    Span("Otros archivos"),
                    Span("OTROS", cls="badge"),
                ),
                Div(cls="file-list")(*[make_card(f, preview=False) for f in other_files]),
            )
        )

    if not files_list:
        groups.append(P("Todavía no has subido archivos.", cls="file-meta"))

    return page(
        "Panel de archivos",
        Div(cls="top-bar")(
            Div(
                H1(f"Hola, {student.name}"),
                P(cls="file-meta")("Desde aquí gestionas todos tus archivos académicos."),
            ),
            Form(method="post", action="/logout")(
                Button("Cerrar sesión", type="submit", cls="secondary outline small"),
            ),
        ),
        Section(cls="panel-section card")(
            H2("Subir nuevo archivo"),
            P("Puedes subir PDFs, Word, Excel, imágenes, etc."),
            Form(method="post", action="/upload")(
                Label("Selecciona un archivo",
                      Input(type="file", name="file", required=True)),
                Div(style="margin-top:0.9rem;")(
                    Button("Subir", type="submit", cls="primary small"),
                ),
            ),
        ),
        Section(cls="files-container")(
            H2("Tus archivos"),
            *groups,
        ),
    )

# Subir archivo
@rt("/upload")
async def post(session, file: UploadFile):
    student = get_current_student(session)
    if not student:
        return RedirectResponse("/login", status_code=303)

    if not file or not file.filename:
        return RedirectResponse("/panel", status_code=303)

    file_bytes = await file.read()

    ext = Path(file.filename).suffix
    stored_name = f"{uuid4().hex}{ext}"
    dest_path = UPLOAD_DIR / stored_name
    dest_path.write_bytes(file_bytes)

    now = datetime.now().isoformat(timespec="seconds")

    files.insert(
        student_id=student.id,
        original_name=file.filename,
        stored_name=stored_name,
        mime_type=file.content_type or "application/octet-stream",
        size=len(file_bytes),
        uploaded_at=now,
    )

    return RedirectResponse("/panel", status_code=303)

# Descargar archivo
@rt("/archivo/{file_id}/descargar")
def get(session, file_id: int):
    student = get_current_student(session)
    if not student:
        return RedirectResponse("/login", status_code=303)

    from fastlite import NotFoundError
    try:
        f = files[file_id]
    except NotFoundError:
        return page("Archivo no encontrado", P("El archivo no existe."))

    if f.student_id != student.id:
        return page("Acceso denegado", P("Este archivo no te pertenece."))

    file_path = UPLOAD_DIR / f.stored_name
    if not file_path.exists():
        return page("Archivo no encontrado", P("El archivo fue eliminado del disco."))

    return FileResponse(file_path, filename=f.original_name, media_type=f.mime_type)

# Versión raw para iframe
@rt("/archivo/{file_id}/raw")
def get(session, file_id: int):
    student = get_current_student(session)
    if not student:
        return RedirectResponse("/login", status_code=303)

    from fastlite import NotFoundError
    try:
        f = files[file_id]
    except NotFoundError:
        return Response("Archivo no encontrado", status_code=404)

    if f.student_id != student.id:
        return Response("No autorizado", status_code=403)

    file_path = UPLOAD_DIR / f.stored_name
    if not file_path.exists():
        return Response("Archivo no encontrado", status_code=404)

    return FileResponse(file_path, media_type=f.mime_type)

# Vista previa (solo PDF e imágenes)
@rt("/archivo/{file_id}/preview")
def get(session, file_id: int):
    student = get_current_student(session)
    if not student:
        return RedirectResponse("/login", status_code=303)

    from fastlite import NotFoundError
    try:
        f = files[file_id]
    except NotFoundError:
        return page("Archivo no encontrado", P("El archivo no existe."))

    if f.student_id != student.id:
        return page("Acceso denegado", P("Este archivo no te pertenece."))

    if not (is_pdf(f) or is_image(f)):
        return RedirectResponse("/panel", status_code=303)

    iframe_html = f'<iframe src="/archivo/{f.id}/raw" class="preview-frame"></iframe>'

    return page(
        f"Vista previa - {f.original_name}",
        Section(cls="card")(
            H2(f"Vista previa: {f.original_name}"),
            P(
                A("⬇ Descargar archivo", href=f"/archivo/{f.id}/descargar",
                  cls="primary outline small")
            ),
            NotStr(iframe_html),
        ),
    )

# Eliminar archivo
@rt("/archivo/{file_id}/eliminar")
def post(session, file_id: int):
    student = get_current_student(session)
    if not student:
        return RedirectResponse("/login", status_code=303)

    from fastlite import NotFoundError
    try:
        f = files[file_id]
    except NotFoundError:
        return RedirectResponse("/panel", status_code=303)

    if f.student_id != student.id:
        return page("Acceso denegado", P("No puedes eliminar este archivo."))

    file_path = UPLOAD_DIR / f.stored_name
    if file_path.exists():
        file_path.unlink()

    files.delete(file_id)
    return RedirectResponse("/panel", status_code=303)

# =========================
# ARRANCAR SERVIDOR
# =========================

serve()
