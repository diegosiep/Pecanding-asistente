# 🔄 DOCUMENTO DE CONTINUIDAD ENTRE IAs — PROYECTO PECANDING-ASISTENTE

> **QUÉ ES ESTO:** Documento portátil para transferir el contexto completo del proyecto entre distintas IA (Vibe/Mistral, Claude, Hermes local, etc.) sin perder información. Para retomar: pega este documento completo al inicio de una conversación nueva y di: *"Lee este documento de continuidad. Es el contexto completo. Confírmame que lo entendiste y dime por dónde seguimos."*
>
> **REGLA DE ORO:** Este documento debe poder leerse solo. Quien lo lea (humano o IA) debe entender TODO sin haber visto las conversaciones previas. La SECCIÓN A es el perfil/accessos (universal). La SECCIÓN B es la tarea activa.

---

# 📋 INSTRUCCIONES PARA LA IA QUE LEE ESTE DOCUMENTO

1. Lee el documento COMPLETO (Sección A + Sección B).
2. Confirma en 3–5 líneas que entendiste: quién es el usuario, cuál es la tarea, en qué punto está y cuál es el siguiente paso.
3. NO repitas trabajo ya hecho (ver B.2 estado actual).
4. NO asumas nada que no esté escrito. Si algo es ambiguo, pregunta una cosa concreta.
5. Respeta el estilo del usuario (Sección A): español, corto, directo, "just do it".
6. **REGLA DURA — eje de congruencia:** antes de cualquier acción sobre un pedido, verificar congruencia **WhatsApp ↔ Drive (hoja WhatsForm) ↔ Notion (PEDIDOS PECANDING)**. Reportar diferencias; **nunca** resolverlas borrando información.
7. **APROBACIÓN POR ACCIÓN:** enviar mensajes, crear/modificar/eliminar registros o archivos → solo con aprobación explícita de Diego en la sesión; por defecto solo redactar borradores. "Deshacer" siempre con procedimiento verificado (ver B.4), nunca borrado silencioso.

---

# SECCIÓN A — PERFIL DEL USUARIO Y ACCESOS (universal)

## Quién es
- **Diego (Diego Sierra)**, Apple ID `diegosiep@icloud.com`. Dueño de **Pecanding** (pastelería en CDMX, lema "Sweet Sinners"). No es programador profesional; construye sus herramientas con ayuda de IA. Trabaja en español, MXN e IVA mexicano.
- Muy detallista con el branding (ver paleta abajo).

## Cómo comunicarse con él
- Español, tono cálido y directo. Mensajes cortos ("sigue", "llénalo"). Conciso: que se HAGA el trabajo más que explicaciones largas. Si algo no se verificó, decirlo; no vender como terminado lo que no lo está. "sii"/"continua" = luz verde para avanzar.

## Branding oficial Pecanding (usar SIEMPRE)
- Paleta: GANACHE `#643219` · DECORATIVE `#D5C2F2` · MILK `#FFF1EA` · SIN `#F9EBF9` · COOKIE `#91BBF9` · CAKEY `#F9D3E6` · CRISPY `#FF7572`.
- Tipografía: Magic Vintage (títulos) / DIN Next W1G (cuerpo). **NO** usar coral viejo `#E8734A` ni la frase "Pastelería Artesanal Premium".

## Cuentas, máquinas y accesos
- **GitHub:** `diegosiep`. Repo del proyecto: **`diegosiep/Pecanding-asistente`**, PR draft **#1** (branch `vibe/csv-data-analyst-b3c03a`).
- **Mistral Studio (workspace):** conectores activos y autenticados: `google_drive_mcp`, `github_app`, `notion`. Skill registrado en el registry: `pecanding-context`.
- **iMac de pecanding:** tiene **Hermes instalado con control de computadora (screen sharing / computer-use) HABILITADO por Diego**. El negocio atiende por WhatsApp **+52 55 5940 7644** desde esa iMac.
- **Modelo local:** Ollama con **`lfm3`** (Liquid Foundation Models, licencia abierta, gratis, 256K contexto; Ollama ≥0.40.13 Linux/Win, ≥0.40.12 macOS). Variantes multimodales (skill §11): `ollama pull lfm3-vl` (visión, 128K — fotos referencia/comestible/toppers de clientas) y `ollama pull lfm3-omni` (omni; en Ollama aún sin entrada de audio). Cambiar en sesión: `/model lfm3-vl`; como default: `hermes config set model lfm3-vl`; volver: `hermes config set model lfm3`.
- **Drive:** carpeta compartida de conversaciones WhatsApp: `https://drive.google.com/drive/folders/1HYOPq-guSd-FFsZAX0Fis_thlpVuEJ10` (carpetas por clienta con `chat.txt`/`chat.md` + `.zip`).

---

# SECCIÓN B — TAREA ACTIVA

> **Versión:** v7.0
> **Última actualización:** 2026-12-03
> **IA que hizo esta actualización:** Vibe (Mistral)

## B.1 — OBJETIVO
Operar los agentes de IA de pecanding:
1. **`csv-data-analyst`** (YA CONSTRUIDO, en PR #1): analista conversacional sobre CSV/hoja de Google Drive — preguntas en lenguaje natural, respuestas con números reales, 4 herramientas fijas sin ejecución de código.
2. **`pecanding-asistente`** (full agent, EN CONSTRUCCIÓN): atención a clientas por WhatsApp + gestión/congruencia de pedidos entre WhatsApp, Drive y Notion.

## B.2 — ESTADO ACTUAL (no repetir)
- Repo `diegosiep/Pecanding-asistente`, PR #1, branch `vibe/csv-data-analyst-b3c03a`, 2 commits:
  - `csv-data-analyst/`: `main.py` (agente Mistral Agents SDK, `connectors=[google_drive_mcp]`, 4 tools `model_access="direct"`, sin sandbox), `csv_tools.py` (lógica pandas), `csv_tools_mcp.py` (servidor FastMCP para Hermes), `Dockerfile`, `pyproject.toml`+`uv.lock`, tests (8 pasan: `uv run --group mcp python -m pytest tests -q`).
  - `skills/pecanding-context/SKILL.md`: skill con todo el contexto operativo (también registrado en Mistral Studio como `pecanding-context` v1).
  - `scripts/install-hermes.sh`: instalador plug-and-play (ver B.4).
- Heremes local: modelo `lfm3` vía Ollama; MCP `csv-tools` expone las 4 herramientas del analista.

## B.3 — DATOS DE REFERENCIA
- **Fuentes de datos:** Drive = hoja de WhatsForm (fuente principal de pedidos; exportable a CSV con `export_mime_type="text/csv"`) + carpeta de chats WhatsApp (link arriba). Notion = **PEDIDOS PECANDING** (bitácora vigente desde 2026-11-23, subpágina por semana, revisión horaria automática; OJO: hay dos páginas «14 al 20 de diciembre de 2026», verificar antes de editar). Craft = histórico pre-2026-11-23, no tocar.
- **Ejemplos clave de conversaciones (nov 2026):** Rossy Cassab = Respuesta **#10880** (eliminar→restaurar con fecha nueva; 02-01-2027→02-12-2026; cerrados por vacaciones hasta 04-ene); Bárbara González **10688/10689** (10689 es el más reciente; no borrar el otro); Lorena Flores (pedido manual 30-11 1:00 pm, mini redondo vainilla Lotus «Chula», sin número de respuesta — no inventar); Ximena murat (conchas muertas, caja 380 MXN, entrega solo Bosques de las Lomas).
- **Reglas de negocio (resumen del PDF de contexto 2026-11-30, ver skill):** cotización solo por `https://whatsform.com/pecandingformulario` (máx. 2 menciones); anticipación 3–5 días + pago 100% al confirmar; envíos solo Bosques de las Lomas; no domingos; no prometer precios/fechas/disponibilidad/alérgenos sin el equipo; voz: tutear, casual, emojis moderados; fotos referencia/comestible/topper son distintas (tabla de medidas Canva en el skill); «registro ≠ confirmado» — conectar con humano para cotizar; privacidad de teléfonos/domicilios de clientas.
- **Escritura:** Notion según tarea; Drive solo si María lo pide; al eliminar un pedido, quitarlo de **ambos** y verificar; leer antes de escribir, comprobar después.

## B.4 — REGLAS DE OPERACIÓN CON COMPUTER-USE (screen sharing en la iMac de pecanding)
- El agente de Hermes **sí controla la computadora** (Diego ya habilitó screen sharing/computer-use en la iMac de pecanding). Por ahí accede a **WhatsApp**: puede hacer clic en todas las conversaciones necesarias para leerlas y checar la congruencia del eje WhatsApp–Drive–Notion.
- Esto aplica igual en **modo agente local completo** y en **modo solo-skill** (el skill `pecanding-context` trae estas mismas reglas). Si el agente no tiene control de pantalla en ese momento, el procedimiento es: indicarle a Diego los clics exactos, o pedirle que comparta pantalla.
- **Enviar/hacer/deshacer (side effects) — siempre con aprobación explícita de Diego por acción:**
  - Por defecto el agente solo **redacta** el mensaje/respuesta y lo muestra para aprobación antes de enviar.
  - Crear/modificar/eliminar pedidos o registros: aprobación explícita; nunca inventar datos (número de respuesta, fecha, pago, dirección, confirmación).
  - **Deshacer** = restauración verificada: recuperar datos disponibles, incorporar la nueva fecha/condiciones, comprobar que no haya duplicados, verificar que Notion y Drive quedaron coherentes; en WhatsApp, «eliminar para todos» solo dentro de la ventana que permite WhatsApp y solo con aprobación. Nunca borrar silenciosamente.
- **Troubleshooting computer-use en macOS (cua-driver):** si `computer_use` falla con "session setup failed / TaskGroup": (1) dar permisos de Accessibility y Screen Recording al binario de cua-driver en System Settings → Privacy & Security, y **reiniciar la Mac** (Screen Recording aplica tras reinicio); (2) `hermes doctor` + `~/.hermes/logs/errors.log`, ejecutar el comando exacto que imprima el error si falta una dependencia; (3) `hermes tools` → toolset `computer_use` activo y no en `disabled_toolsets`; (4) `HERMES_API_TIMEOUT=1800` en `~/.hermes/.env`.
- **Fallbacks del eje de congruencia:** WhatsApp = computer_use sobre WhatsApp Web/Desktop, o gateway WhatsApp de Hermes (`hermes setup gateway`), o chats exportados en Drive; datos del formulario = la página whatsform.com es el formulario en blanco, los datos viven en la hoja de Google vinculada (leer con MCP gdrive); Notion = MCP de Notion (PEDIDOS PECANDING). Nunca llenar el WhatsForm de un pedido real ni enviar mensajes sin aprobación explícita de Diego.

## B.5 — CÓMO CORRER (plug-and-play)
```bash
git clone https://github.com/diegosiep/Pecanding-asistente.git
cd Pecanding-asistente && git checkout vibe/csv-data-analyst-b3c03a
bash scripts/install-hermes.sh        # instala el skill en ~/.hermes/skills, configura modelo Ollama lfm3 y mcp_servers.csv-tools (con backup de config.yaml)
ollama pull lfm3                       # si aún no está (Ollama >= 0.40.13)
hermes chat                            # y en el chat: /pecanding-context <tarea>
```
- Falta manual: MCP de Google Drive con OAuth (el conector `google_drive_mcp` de Studio solo existe dentro de Studio; en Hermes se usa un MCP de Drive standalone, p.ej. `npx -y @modelcontextprotocol/server-gdrive`).
- Alternativa sin Hermes (ruta Mistral SDK): `cd csv-data-analyst && AGENT_PROVIDER=ollama AGENT_MODEL=lfm3 MISTRAL_API_KEY=<key gratis La Plateforme> uv run --env-file .env agents chat`.
- Tests: `cd csv-data-analyst && uv run --group mcp python -m pytest tests -q` (8 pasan).
- Deploy administrado en Mistral Cloud (de paga, durable, link Vibe Code Web): `agents deploy` desde `csv-data-analyst/` (build_directory=`csv-data-analyst`).

## B.6 — PRÓXIMOS PASOS
1. Armar el **full agent** `pecanding-asistente` (identidad = reglas del skill/PDF; MCPs: gdrive + notion + computer-use para WhatsApp en la iMac). Modo inicial: **solo redacta** respuestas; enviar requiere aprobación por mensaje.
2. Reconciliación semanal Notion↔Drive pedido por pedido (reportar diferencias, no borrar).
3. Analítica: `csv-data-analyst` sobre la hoja WhatsForm exportada a CSV.
4. Opcional: workflow de CI (pytest) en el repo; mergear PR #1 a main.
5. Probar variantes Liquid multimodales `lfm3-vl` / `lfm3-omni` (ver skill §11): pull + `/model lfm3-vl` en hermes chat; `lfm3` (texto 1.7B/256K, tool-calling nativo) sigue siendo el default recomendado para el agente.

## B.7 — HISTORIAL (tareas cerradas, referencia)
- v1–v6 (jul 2026, Claude/Cowork): Manual del Colaborador Pecanding y Reglamento de Cocina (docx con branding; ver historial del template original). Cerradas.
