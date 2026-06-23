import streamlit as st
import anthropic
import base64
import json
import io
from datetime import datetime
import pandas as pd

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="JPV — Agente de Auditoría",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CUSTOM CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Palette */
:root {
    --navy: #1B3A5C;
    --teal: #1A7A6E;
    --teal-l: #EAF4F2;
    --red: #C0392B;
    --red-l: #FDF3F2;
    --amber: #D4700A;
    --amber-l: #FFF8F0;
    --green: #1A6B3C;
    --green-l: #F0FBF5;
}
.stApp { background-color: #F7F8FA; }
section[data-testid="stSidebar"] { background-color: #FFFFFF; border-right: 1px solid #E2E8F0; }
.block-container { padding-top: 1.5rem; }

/* Header */
.jpv-header {
    display: flex; align-items: center; gap: 12px;
    padding: 12px 0 20px;
    border-bottom: 3px solid var(--teal);
    margin-bottom: 24px;
}
.jpv-logo {
    width: 40px; height: 40px; background: var(--navy);
    border-radius: 8px; display: flex; align-items: center; justify-content: center;
    color: white; font-weight: 800; font-size: 12px; letter-spacing: -0.5px;
}
.jpv-title { font-size: 22px; font-weight: 800; color: var(--navy); margin: 0; }
.jpv-sub { font-size: 12px; color: #9AA3B0; margin: 0; }

/* Severity pills */
.pill-critical {
    display: inline-block; background: var(--red-l); color: var(--red);
    padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 700;
    border: 1px solid #f5c1c1;
}
.pill-warning {
    display: inline-block; background: var(--amber-l); color: var(--amber);
    padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 700;
    border: 1px solid #f8d9a8;
}
.pill-info {
    display: inline-block; background: #EFF6FF; color: #2563EB;
    padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 700;
    border: 1px solid #bfdbfe;
}
.pill-ok {
    display: inline-block; background: var(--green-l); color: var(--green);
    padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 700;
    border: 1px solid #9FE1CB;
}

/* Finding cards */
.fcard {
    background: white; border-radius: 10px; border: 1px solid #E2E8F0;
    margin-bottom: 10px; overflow: hidden;
}
.fcard-inner { display: flex; gap: 0; }
.fcard-bar { width: 5px; flex-shrink: 0; }
.fcard-bar-c { background: var(--red); }
.fcard-bar-w { background: var(--amber); }
.fcard-bar-i { background: #3B82F6; }
.fcard-bar-o { background: var(--green); }
.fcard-body { padding: 12px 14px; flex: 1; }
.fcard-title { font-size: 14px; font-weight: 700; color: #1A202C; margin-bottom: 4px; }
.fcard-detail { font-size: 13px; color: #4A5568; line-height: 1.5; }
.fcard-vals { margin-top: 6px; }
.val-found {
    display: inline-block; background: var(--red-l); color: var(--red);
    padding: 2px 8px; border-radius: 4px; font-family: monospace; font-size: 12px;
    border: 1px solid #f5c1c1; margin: 2px 2px 0;
}
.val-exp {
    display: inline-block; background: var(--teal-l); color: var(--teal);
    padding: 2px 8px; border-radius: 4px; font-family: monospace; font-size: 12px;
    border: 1px solid #9FE1CB; margin: 2px 2px 0;
}
.val-label { font-size: 11px; color: #9AA3B0; }

/* Summary boxes */
.summary-box {
    padding: 16px; border-radius: 10px; text-align: center;
    border: 1px solid; margin-bottom: 4px;
}
.box-critical { background: var(--red-l); border-color: #f5c1c1; }
.box-warning { background: var(--amber-l); border-color: #f8d9a8; }
.box-info { background: #EFF6FF; border-color: #bfdbfe; }
.box-ok { background: var(--green-l); border-color: #9FE1CB; }
.box-num { font-size: 32px; font-weight: 800; line-height: 1; }
.box-lbl { font-size: 11px; font-weight: 600; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.5px; }
.num-c { color: var(--red); } .num-w { color: var(--amber); }
.num-i { color: #2563EB; } .num-o { color: var(--green); }

/* Doc info card */
.doc-card {
    background: white; border-radius: 10px; border: 1px solid #E2E8F0;
    padding: 16px 20px; margin-bottom: 20px;
}
.doc-card-title { font-size: 16px; font-weight: 800; color: var(--navy); margin-bottom: 8px; }
.doc-meta { display: flex; flex-wrap: wrap; gap: 8px; }
.doc-tag {
    display: inline-flex; align-items: center; gap: 5px;
    background: #F7F8FA; border: 1px solid #E2E8F0;
    padding: 3px 10px; border-radius: 20px; font-size: 12px; color: #4A5568;
}

/* Section labels */
.sec-label {
    font-size: 11px; font-weight: 700; color: #9AA3B0;
    text-transform: uppercase; letter-spacing: 0.7px;
    margin-bottom: 8px; margin-top: 16px;
}
.divider { border: none; border-top: 1px solid #E2E8F0; margin: 16px 0; }

/* Planilla badge */
.planilla-badge {
    display: flex; align-items: center; gap: 8px;
    background: var(--teal-l); border: 1px solid #9FE1CB;
    border-radius: 8px; padding: 8px 12px; margin-top: 8px;
    font-size: 12px; color: #085041;
}
</style>
""", unsafe_allow_html=True)

# ── CATEGORIES ────────────────────────────────────────────────────────────────
CATEGORIES = {
    "identificacion": "🪪 Identificación del caso",
    "cruce_planilla": "📊 Cruce con planilla maestra",
    "fechas":         "📅 Fechas y cronología",
    "aritmetica":     "🔢 Aritmética de reserva",
    "consistencia":   "🔗 Consistencia interna",
    "campos":         "☑️ Campos obligatorios",
    "redaccion":      "✍️ Redacción y ortografía",
    "fotografias":    "📷 Fotografías",
}

CAT_DEFS = {
    "identificacion": """CAT 1 — IDENTIFICACIÓN: Verifica presencia y coherencia: número de liquidación, número de siniestro, número de póliza (revisa si parece confundido con patente u otro identificador), nombre del asegurado con RUT formato XX.XXX.XXX-X, nombre del asegurador, corredor o "Directo" explícito, ajustador a cargo, ejecutivo de compañía, dirección siniestro, ramo, cobertura específica. Reporta campos vacíos e inconsistencias portada/cuerpo.""",
    "cruce_planilla": """CAT 2 — CRUCE PLANILLA MAESTRA: Se adjunta planilla Excel con el registro oficial de casos JPV con columnas: Número de caso, Número de siniestro, Ramo de caso, Compañía de seguros, Corredora, Ajustador senior, Asegurado, Póliza de seguros, Estado, Divisa, Perdida bruta, Deducible, Monto asegurado, Fecha de ocurrencia, Fecha de denuncio, Fecha de asignación. Busca el caso en la planilla por número de liquidación o siniestro. Si no existe: hallazgo CRÍTICO. Si existe: cruza y reporta discrepancias exactas en cada campo, indicando valor en informe vs valor en planilla.""",
    "fechas": """CAT 3 — FECHAS: Secuencia obligatoria: Siniestro ≤ Denuncia ≤ Asignación ≤ Inspección ≤ Informe. Detecta: orden imposible, fechas futuras (hoy 22-06-2026), fechas antes del 2000, firma anterior al informe, brecha siniestro-denuncia >5 días (indicar días exactos), formatos literales "DD/MM/AAAA".""",
    "aritmetica": """CAT 4 — ARITMÉTICA: (1) Pérdida Probable − Deducible = Pérdida Indemnizable; (2) Pérdida Indemnizable + Honorarios + Gastos + IVA = Total Reserva; (3) IVA ≈ 19% Honorarios ±1; (4) conversión moneda con tipo de cambio declarado; (5) mismo monto con cifras distintas = crítico. Indica valor encontrado y valor correcto esperado.""",
    "consistencia": """CAT 5 — CONSISTENCIA: N° liquidación cuerpo = portada; N° siniestro cuerpo = portada; asegurado cuerpo = portada; firmante = ajustador declarado; tipo informe título concuerda contenido; no hay afirmaciones contradictorias.""",
    "campos": """CAT 6 — CAMPOS OBLIGATORIOS: Correo o teléfono contacto asegurado; rol del contacto; actividad/tipo negocio; recupero legal (mínimo "No existe"); recupero físico (mínimo "No existe"); tipo pérdida Total/Parcial; porcentaje asegurado con valor si ≠ 100%.""",
    "redaccion": """CAT 7 — REDACCIÓN: Palabras mal escritas en español; marcadores sin reemplazar ("XXXXXXX","[COMPLETAR]","[INSERTAR]","DD/MM/AAAA","N/A" sin contexto,"TBD"); introducción de otro tipo de informe; errores de género; párrafos copiados con datos incorrectos; "extraoficial" o "se presume" en IFL.""",
    "fotografias": """CAT 8 — FOTOGRAFÍAS: Sección fotográfica presente; mínimo 3 fotos; leyenda técnica por foto (no solo "Foto 1"); placeholders sin imagen real.""",
}

SEV_COLORS = {
    "critical": ("🔴", "#C0392B", "fcard-bar-c", "pill-critical"),
    "warning":  ("🟡", "#D4700A", "fcard-bar-w", "pill-warning"),
    "info":     ("🔵", "#2563EB", "fcard-bar-i", "pill-info"),
    "ok":       ("🟢", "#1A6B3C", "fcard-bar-o", "pill-ok"),
}
SEV_LABELS = {"critical": "Crítico", "warning": "Alerta", "info": "Info", "ok": "OK"}
SEV_ORDER  = {"critical": 0, "warning": 1, "info": 2, "ok": 3}

# ── BUILD PROMPT ──────────────────────────────────────────────────────────────
def build_system_prompt(selected_cats, has_planilla):
    active_defs = []
    for cat_id in selected_cats:
        if cat_id == "cruce_planilla" and not has_planilla:
            continue
        if cat_id in CAT_DEFS:
            active_defs.append(CAT_DEFS[cat_id])

    return f"""Eres auditor técnico especializado en informes de liquidación de seguros industriales y mineros de JPV Asociados, Chile. Detectas inconsistencias verificables objetivamente, sin juicios metodológicos sobre cobertura o ajuste.

Devuelve ÚNICAMENTE JSON válido con esta estructura exacta. Sin texto adicional ni markdown:
{{
  "documento": {{
    "tipo": "Informe de Reserva | Informe Intermedio | Informe de Liquidación | Addéndum | Otro",
    "numero_liquidacion": "string o null",
    "numero_siniestro": "string o null",
    "asegurado": "string o null",
    "asegurador": "string o null",
    "ajustador": "string o null",
    "fecha_informe": "string o null"
  }},
  "resumen": {{"total": 0, "criticos": 0, "alertas": 0, "info": 0}},
  "hallazgos": [
    {{
      "categoria": "identificacion|cruce_planilla|fechas|aritmetica|consistencia|campos|redaccion|fotografias",
      "severidad": "critical|warning|info|ok",
      "titulo": "string descriptivo máx 80 chars",
      "detalle": "string con valores exactos del documento",
      "valor_encontrado": "string o null",
      "valor_esperado": "string o null"
    }}
  ]
}}

Reglas: critical=invalida el doc, warning=corregir antes emitir, info=menor, ok=destacadamente bien (máx 2). Sin hallazgos en categoría → no incluir. Valores exactos del documento siempre.

CATEGORÍAS A REVISAR:
{chr(10).join(active_defs)}"""

# ── CALL API ──────────────────────────────────────────────────────────────────
def run_audit(api_key, informe_b64, informe_tipo, planilla_b64, selected_cats):
    client = anthropic.Anthropic(api_key=api_key)
    has_planilla = planilla_b64 is not None and "cruce_planilla" in selected_cats

    system_prompt = build_system_prompt(selected_cats, has_planilla)

    user_content = [{"type": "text", "text": "Audita este documento de liquidación de seguros JPV."}]

    if informe_tipo == "pdf":
        user_content.append({
            "type": "document",
            "source": {"type": "base64", "media_type": "application/pdf", "data": informe_b64}
        })
    else:
        user_content.append({
            "type": "document",
            "source": {"type": "base64", "media_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "data": informe_b64}
        })

    if has_planilla:
        user_content.append({"type": "text", "text": "Planilla maestra Excel oficial JPV:"})
        user_content.append({
            "type": "document",
            "source": {"type": "base64", "media_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "data": planilla_b64}
        })

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4000,
        system=system_prompt,
        messages=[{"role": "user", "content": user_content}]
    )

    raw = response.content[0].text
    clean = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(clean)

# ── RENDER FINDING CARD ───────────────────────────────────────────────────────
def render_card(f):
    sev = f.get("severidad", "info")
    bar_cls, pill_cls = SEV_COLORS.get(sev, ("🔵","#3B82F6","fcard-bar-i","pill-info"))[2], SEV_COLORS.get(sev,("🔵","#3B82F6","fcard-bar-i","pill-info"))[3]
    label = SEV_LABELS.get(sev, sev)
    titulo = f.get("titulo", "")
    detalle = f.get("detalle", "")
    vf = f.get("valor_encontrado")
    ve = f.get("valor_esperado")

    vals_html = ""
    if vf:
        vals_html += f'<span class="val-label">Encontrado: </span><span class="val-found">{vf}</span>'
    if ve:
        vals_html += f'<span class="val-label"> → Esperado: </span><span class="val-exp">{ve}</span>'
    if vals_html:
        vals_html = f'<div class="fcard-vals">{vals_html}</div>'

    st.markdown(f"""
    <div class="fcard">
      <div class="fcard-inner">
        <div class="fcard-bar {bar_cls}"></div>
        <div class="fcard-body">
          <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px">
            <div class="fcard-title">{titulo}</div>
            <span class="{pill_cls}">{label}</span>
          </div>
          <div class="fcard-detail">{detalle}</div>
          {vals_html}
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;padding:4px 0 16px;border-bottom:1px solid #E2E8F0;margin-bottom:16px">
      <div style="width:32px;height:32px;background:#1B3A5C;border-radius:7px;display:flex;align-items:center;justify-content:center;color:white;font-weight:800;font-size:11px">JPV</div>
      <div>
        <div style="font-size:13px;font-weight:700;color:#1B3A5C">Agente de Auditoría</div>
        <div style="font-size:11px;color:#9AA3B0">v1.1 · JPV Asociados</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # API Key
    st.markdown('<div class="sec-label">API Key Anthropic</div>', unsafe_allow_html=True)
    api_key = st.text_input("", type="password", placeholder="sk-ant-...", label_visibility="collapsed")
    if api_key:
        st.success("✓ API key configurada", icon=None)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Informe upload
    st.markdown('<div class="sec-label">1 — Informe a auditar</div>', unsafe_allow_html=True)
    informe_file = st.file_uploader("Informe", type=["pdf", "docx"], label_visibility="collapsed")
    if informe_file:
        tipo = "pdf" if informe_file.name.lower().endswith(".pdf") else "docx"
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:8px;padding:7px 10px;background:#EEF3F9;border:1px solid #C3D8EF;border-radius:7px;margin-top:4px">
          <span style="font-size:16px">{"📄" if tipo=="pdf" else "📝"}</span>
          <div style="flex:1;min-width:0">
            <div style="font-size:11px;font-weight:600;color:#1B3A5C;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{informe_file.name}</div>
            <div style="font-size:10px;color:#9AA3B0">{tipo.upper()} · {informe_file.size//1024} KB</div>
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Planilla upload
    st.markdown('<div class="sec-label">2 — Planilla maestra <span style="font-weight:400;text-transform:none;letter-spacing:0">(opcional)</span></div>', unsafe_allow_html=True)
    planilla_file = st.file_uploader("Planilla", type=["xlsx", "xls", "csv"], label_visibility="collapsed")
    if planilla_file:
        st.markdown(f"""
        <div class="planilla-badge">
          📊 <strong>{planilla_file.name}</strong> · {planilla_file.size//1024} KB<br>
          <small>El agente cruzará datos contra el registro oficial</small>
        </div>""", unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Categories
    st.markdown('<div class="sec-label">3 — Categorías a revisar</div>', unsafe_allow_html=True)
    selected_cats = []
    for cat_id, cat_name in CATEGORIES.items():
        disabled = (cat_id == "cruce_planilla" and planilla_file is None)
        default = not disabled
        if st.checkbox(cat_name, value=default, disabled=disabled, key=f"cat_{cat_id}"):
            selected_cats.append(cat_id)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Run button
    can_run = bool(api_key and informe_file and selected_cats)
    run_btn = st.button(
        "▶  Auditar informe",
        disabled=not can_run,
        use_container_width=True,
        type="primary"
    )
    if not api_key:
        st.caption("⚠️ Ingresa la API key para continuar")
    elif not informe_file:
        st.caption("⚠️ Sube un informe para continuar")

# ── MAIN AREA ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="jpv-header">
  <div class="jpv-logo">JPV</div>
  <div>
    <div class="jpv-title">Agente de Auditoría de Informes</div>
    <div class="jpv-sub">JPV Asociados · Revisión automática de inconsistencias · v1.1</div>
  </div>
</div>
""", unsafe_allow_html=True)

# Initial state
if "result" not in st.session_state:
    st.session_state.result = None

if not run_btn and st.session_state.result is None:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**Paso 1:** Ingresa tu API key de Anthropic en la barra lateral")
    with col2:
        st.info("**Paso 2:** Sube el informe a auditar (PDF o DOCX)")
    with col3:
        st.info("**Paso 3:** Opcionalmente sube la planilla maestra y ejecuta")
    st.markdown("""
    ---
    **Categorías de revisión disponibles:**
    - 🪪 **Identificación** — Campos del encabezado, RUT, póliza, corredor
    - 📊 **Cruce con planilla** — Validación contra el registro oficial JPV
    - 📅 **Fechas** — Cronología, brechas de denuncia, fechas imposibles
    - 🔢 **Aritmética** — Reserva, deducible, IVA, totales
    - 🔗 **Consistencia** — Portada vs. cuerpo, tipo de informe, contradicciones
    - ☑️ **Campos obligatorios** — Contacto, recupero, tipo de pérdida
    - ✍️ **Redacción** — Ortografía, placeholders, copy-paste
    - 📷 **Fotografías** — Presencia, leyendas, mínimos
    """)

# Run audit
if run_btn:
    with st.spinner("El agente está analizando el informe..."):
        try:
            # Encode files
            informe_bytes = informe_file.read()
            informe_b64 = base64.b64encode(informe_bytes).decode()
            informe_tipo = "pdf" if informe_file.name.lower().endswith(".pdf") else "docx"

            planilla_b64 = None
            if planilla_file and "cruce_planilla" in selected_cats:
                planilla_b64 = base64.b64encode(planilla_file.read()).decode()

            # Show progress
            progress_bar = st.progress(0)
            status_text = st.empty()
            for i, cat in enumerate(selected_cats):
                status_text.text(f"Revisando: {CATEGORIES.get(cat, cat)}...")
                progress_bar.progress((i + 1) / len(selected_cats))

            # Call API
            result = run_audit(api_key, informe_b64, informe_tipo, planilla_b64, selected_cats)
            st.session_state.result = result
            progress_bar.progress(1.0)
            status_text.text("✓ Auditoría completada")
            import time; time.sleep(0.5)
            progress_bar.empty(); status_text.empty()

        except anthropic.AuthenticationError:
            st.error("❌ API key inválida. Verifica que sea correcta en el panel de Anthropic.")
        except anthropic.APIError as e:
            st.error(f"❌ Error de API: {e}")
        except json.JSONDecodeError:
            st.error("❌ Error al parsear la respuesta del agente. Intenta de nuevo.")
        except Exception as e:
            st.error(f"❌ Error inesperado: {e}")

# Show results
if st.session_state.result:
    result = st.session_state.result
    doc = result.get("documento", {})
    resumen = result.get("resumen", {})
    hallazgos = result.get("hallazgos", [])

    # Document info card
    st.markdown(f"""
    <div class="doc-card">
      <div class="doc-card-title">{doc.get('tipo','—')} — Liquidación N° {doc.get('numero_liquidacion','—')}</div>
      <div class="doc-meta">
        <span class="doc-tag">👤 {doc.get('asegurado','—')}</span>
        <span class="doc-tag">🏢 {doc.get('asegurador','—')}</span>
        <span class="doc-tag">👷 {doc.get('ajustador','—')}</span>
        <span class="doc-tag">📄 Sin. {doc.get('numero_siniestro','—')}</span>
        <span class="doc-tag">📅 {doc.get('fecha_informe','—')}</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Summary counters
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="summary-box box-critical"><div class="box-num num-c">{resumen.get("criticos",0)}</div><div class="box-lbl num-c">Críticos</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="summary-box box-warning"><div class="box-num num-w">{resumen.get("alertas",0)}</div><div class="box-lbl num-w">Alertas</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="summary-box box-info"><div class="box-num num-i">{resumen.get("info",0)}</div><div class="box-lbl num-i">Info</div></div>', unsafe_allow_html=True)
    with col4:
        total = resumen.get("total", len(hallazgos))
        st.markdown(f'<div class="summary-box" style="background:#F7F8FA;border-color:#E2E8F0"><div class="box-num" style="color:#1B3A5C">{total}</div><div class="box-lbl" style="color:#9AA3B0">Total</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    if not hallazgos:
        st.success("✅ No se detectaron inconsistencias en las categorías seleccionadas.")
    else:
        # Tabs by category
        hall_sorted = sorted(hallazgos, key=lambda x: SEV_ORDER.get(x.get("severidad","info"), 9))

        cats_with_findings = []
        cat_map = {}
        for h in hall_sorted:
            cat = h.get("categoria","otro")
            if cat not in cat_map:
                cat_map[cat] = []
            cat_map[cat].append(h)
        
        tab_labels = ["Todos"] + [CATEGORIES.get(c, c) for c in cat_map.keys()]
        tabs = st.tabs(tab_labels)

        with tabs[0]:
            for f in hall_sorted:
                render_card(f)

        for i, (cat_id, cat_halls) in enumerate(cat_map.items()):
            with tabs[i + 1]:
                for f in sorted(cat_halls, key=lambda x: SEV_ORDER.get(x.get("severidad","info"), 9)):
                    render_card(f)

    # Export button
    st.markdown("---")
    col1, col2 = st.columns([1, 3])
    with col1:
        export_data = {
            "auditoria": {
                "fecha": datetime.now().strftime("%d-%m-%Y %H:%M"),
                "documento": doc,
                "resumen": resumen,
                "hallazgos": hallazgos
            }
        }
        st.download_button(
            "⬇ Exportar resultados JSON",
            data=json.dumps(export_data, ensure_ascii=False, indent=2),
            file_name=f"auditoria_liq{doc.get('numero_liquidacion','')}.json",
            mime="application/json"
        )
    with col2:
        if st.button("🔄 Nueva auditoría"):
            st.session_state.result = None
            st.rerun()
