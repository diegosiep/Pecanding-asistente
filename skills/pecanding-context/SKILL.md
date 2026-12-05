---
name: pecanding-context
description: "Contexto completo del proyecto Pecanding-asistente: reglas operativas de la pastelería pecanding (PDF de contexto 2026-11-30), fuentes de datos (Drive/Notion/Craft), conversaciones de clientas de ejemplo, el agente csv-data-analyst ya construido (Mistral Agents SDK + servidor MCP para Hermes, modelo local Liquid LFM vía Ollama) y el roadmap del agente completo de atención a clientas."
---

# Pecanding — contexto del proyecto

## 0. Proyecto y repo
- Repo: https://github.com/diegosiep/Pecanding-asistente — PR draft **#1**, branch `vibe/csv-data-analyst-b3c03a`.
- `csv-data-analyst/` — agente analítico conversacional sobre CSV en Google Drive (ver §4).
- Este skill: `skills/pecanding-context/SKILL.md`.
- Personas: **María** da instrucciones y confirma cambios operativos; **Diego** administra automatizaciones. Las decisiones comerciales/excepciones van al equipo, no las decide la IA sola.

## 1. El negocio (resumen del PDF "Pecanding · Contexto operativo para entrenamiento de IA", corte 2026-11-30)
- Marca: **pecanding · SWEET SINNERS**, pastelería en CDMX, pasteles personalizados y decoración a mano.
- Contacto: WhatsApp **+52 55 5940 7644**, ventas@pecanding.com, @pecanding, pecanding.com. Atención por mensaje, no llamadas.
- Recolección: Av. Stim #10, primer piso, Lomas del Chamizal, CDMX (confirmar horarios vigentes antes de prometer).
- Voz de marca: cercana, casual, **tutear**, emojis con moderación, alegre y retro. **Nunca** usar «Pastelería Artesanal Premium».
- Producto: tamaños mini/mediano/grande/extra grande (mediano 8–12 porciones, grande 14–18, XL 20–26 — histórico, verificar); formas redonda/corazón/domo; pan vainilla o chocolate; rellenos ejemplo Nutella/Lotus/dulce de leche; buttercream, betún de queso y de chocolate son distintos (el de chocolate no se pinta). Campos de pedido distintos: no intercambiar ni completar con suposiciones. Conservar texto/dedicatoria exacto.
- Alérgenos: trigo, azúcar, huevo, mantequilla, lácteos; cocina con nueces, cacahuate, soya, ajonjolí. **Nunca prometer** vegano/keto/sin gluten/sin alérgenos.
- Precio: lo determina el equipo; los pedidos anteriores no son lista de precios vigente.

## 2. Reglas de atención a clientas (lo esencial)
1. Cotizar/solicitar pastel personalizado **solo por el formulario**: https://whatsform.com/pecandingformulario (mencionarlo máx. 2 veces, sin presionar).
2. No prometer fechas, diseños, cupos, ingredientes, pagos o disponibilidad sin confirmar el equipo. Regla general: **anticipación 3–5 días y pago completo (100%) al confirmar**; excepciones solo validadas por el equipo.
3. Envíos solo a **Bosques de las Lomas**; fuera de zona, ofrecer recolección (sujeto a confirmación). **No operar en domingo**; sábados hay discrepancias — verificar. (Caso real 2026-11-30: cerrados por vacaciones, abren hasta el 4 de enero.)
4. Tras el formulario, los cambios se gestionan cancelando y llenando uno nuevo; **no cancelar automáticamente**, confirmar con el equipo.
5. «¿Todo correcto?» no equivale a confirmación de la clienta. No afirmar pago recibido sin evidencia. «Registro no es igual a confirmado»: conectar con una persona del equipo para cotización.
6. Si hay dudas: resumir datos conocidos y señalar lo que falta; preguntar una cosa concreta antes de actuar.
7. Fotos: **referencia** (cómo debe verse), **comestible** (se imprime en el pastel), **cake topper** (aparte, en palitos) — no asumir que una cumple otra función. Canva: trabajar sobre copia de «Copy of pastel torero (Photo Collage)», nunca la plantilla original; medidas círculo completo/fotito/gorrito: mini 11.2/8–9/8 cm, mediano 16.8/12–12.5/11.5, grande 17.6/13–13.5/12.5, XL 18.8/14.5/13.5 (formato 25×20 cm, guías 2 cm); fotito cake ≈75% del pastel; si un enlace no abre, reportar, no sustituir.

## 3. Dónde vive la información y reglas de escritura
- **Drive = hoja de WhatsForm** (fuente principal de pedidos por formulario), exportable como CSV.
- **Carpeta compartida de conversaciones WhatsApp**: https://drive.google.com/drive/folders/1HYOPq-guSd-FFsZAX0Fis_thlpVuEJ10 — carpetas por clienta con `chat.txt`/`chat.md` y `.zip`. Ejemplos clave (nov 2026, temporada invierno/pan de muerto y conchas): **Rossy Cassab = Respuesta #10880** (eliminar→restaurar con nueva fecha; 02-01-2027→02-12-2026; cerrados hasta 04-01), **Bárbara González 10688/10689** (10689 es el más reciente; no borrar el otro por inferencia), **Lorena Flores** (pedido manual 30-11 1:00 pm, mini redondo vainilla Lotus «Chula», sin número de respuesta — no inventar), **Ximena murat** (conchas muertas, caja 380 MXN, entrega solo Bosques de las Lomas).
- **Notion: PEDIDOS PECANDING** — bitácora vigente desde 2026-11-23, subpágina por semana; el agente revisa semanas cada hora. Ojo: existen dos páginas «14 al 20 de diciembre de 2026» — verificar antes de editar, no fusionar.
- **Craft** = archivo histórico (antes del 2026-11-23); no es el registro actual, no modificar salvo que se pida.
- Escritura: actualizar **Notion** según la tarea; escribir en **Drive solo si María lo pide expresamente**; al eliminar un pedido, quitarlo de **ambos** y verificar; conservar notas/fotos manuales válidas; leer el registro actual antes de escribir y comprobar después; reportar diferencias entre fuentes, no resolverlas borrando.
- Privacidad: teléfonos y domicilios de clientas son privados; no incluirlos en ejemplos de entrenamiento.

## 4. Agente csv-data-analyst (ya construido en el repo)
- Ubicación: `csv-data-analyst/`. Repo PR #1.
- Hace: le das un link de CSV/Sheet de Drive y preguntas en lenguaje natural; responde con números reales.
- **Solo 4 herramientas fijas, sin ejecución de código arbitrario** (sin sandbox): `load_csv`, `describe_columns`, `filter_rows` (`==`,`!=`,`>`,`>=`,`<`,`<=`,`contains`,`isin`…), `group_by_aggregate` (`sum/mean/median/min/max/count/nunique`). Lógica en `csv_tools.py`; servidor MCP FastMCP en `csv_tools_mcp.py`.
- Conector `google_drive_mcp` (Studio) para leer Drive; en Hermes, un MCP de Drive standalone.
- Sesiones persistentes: los follow-ups reutilizan el archivo cargado.
- Corre **gratis y local**: `ollama pull lfm3` + Hermes con `model: {provider: custom, base_url: http://localhost:11434/v1, default: lfm3}` y `mcp_servers.csv-tools → uv run --directory <repo>/csv-data-analyst --group mcp csv_tools_mcp.py` (ver README del subproyecto; `disabled_toolsets` quita terminal/code/browser; `HERMES_API_TIMEOUT=1800`; Ollama ≥0.40.13 para lfm3; Hermes exige ≥64K de contexto servido).
- Alternativa SDK: `AGENT_PROVIDER=ollama AGENT_MODEL=lfm3 MISTRAL_API_KEY=<key gratis> uv run --env-file .env agents chat` (usa el conector google_drive_mcp de Studio).
- Deploy administrado de paga (opcional, después): `agents deploy` desde este repo (`build_directory=csv-data-analyst`) con modelo de API Mistral; da link de Vibe Code Web (`chat.mistral.ai/managed-agents/...`).
- Tests: `cd csv-data-analyst && uv run --group mcp python -m pytest tests -q` (8 pasan).
- Límites (env): MAX_CSV_CHARS=2M, MAX_ROWS=200k, MAX_RETURN_ROWS=100, MAX_GROUPS=500.

## 5. Roadmap — el "full agent" (próximo paso)
1. **pecanding-asistente** (atención a clientas): identidad = reglas de §1–§2 (este skill como SOUL.md/skill en Hermes); MCPs: Google Drive (chats + hoja WhatsForm) y Notion (PEDIDOS PECANDING).
2. Modo inicial **solo redacta respuestas** en voz de marca para que un humano envíe (seguro; el PDF dice registro ≠ confirmado). Computer-use sobre WhatsApp Web (MCP `computer-use-linux` de Nous, local) solo después, con aprobación humana por mensaje.
3. Tareas operativas: alta/modificación/eliminación de pedidos en Notion (+Drive solo si María autoriza), reconciliación semanal Notion↔Drive pedido por pedido, jamón: nunca inventar número de respuesta, fecha, pago, dirección, confirmación.
4. Analítica: csv-data-analyst sobre la hoja WhatsForm exportada a CSV (ventas por semana, productos más pedidos, etc.).

## 6. Cheat sheet
```bash
git clone https://github.com/diegosiep/Pecanding-asistente.git
cd Pecanding-asistente/csv-data-analyst && uv run --group mcp python -m pytest tests -q   # tests
ollama pull lfm3                                        # modelo local Liquid (gratis, texto 1.7B/256K)
ollama pull lfm3-vl                                     # variante visión (fotos de clientas, 128K) — ver §11
ollama pull lfm3-omni                                   # variante omni (imagen+voz) — ver §11
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash   # app Hermes
hermes chat                                             # chatear con el agente
/model lfm3-vl                                          # dentro de hermes chat: probar VL en la sesión
hermes config set model lfm3                           # volver al modelo de texto por defecto
# Studio/Vibe (ruta Mistral): AGENT_PROVIDER=ollama AGENT_MODEL=lfm3 uv run --env-file .env agents chat
```

## 7. Puntos abiertos a confirmar con el equipo (del PDF §9)
Horarios vigentes y entregas en sábado; estado actual del pedido 10880 y coherencia Notion↔Drive; si 10688/10689 de Bárbara son pedidos independientes o duplicados; política exacta de cambios/devoluciones fuera del flujo del formulario; disponibilidad/precios actuales (no tratar ejemplos históricos como catálogo); qué página «14 al 20 de diciembre de 2026» es la correcta en la bitácora.

## 8. Eje de congruencia WhatsApp–Drive–Notion (REGLA DURA) + computer-use por screen sharing
- Antes de actuar sobre cualquier pedido, verificar congruencia entre **WhatsApp ↔ Drive (hoja WhatsForm) ↔ Notion (PEDIDOS PECANDING)**. Reportar diferencias; **nunca** resolverlas borrando información. Leer el registro actual antes de escribir; comprobar después. Al eliminar un pedido: quitarlo de Notion Y de Drive y verificar ambos.
- Acceso a WhatsApp: el agente de Hermes controla la **iMac de pecanding vía screen sharing / computer-use** (ya habilitado por Diego) y puede hacer clic en todas las conversaciones necesarias para leerlas y checar la congruencia. Esto aplica igual en modo agente local completo y en modo solo-skill (este documento). Si en ese momento no hay control de pantalla: indicar a Diego los clics exactos o pedirle que comparta pantalla.
- Enviar / hacer / deshacer (side effects) **siempre con aprobación explícita de Diego por acción**; por defecto solo redactar borradores. Deshacer = restauración verificada (datos disponibles + nueva fecha/condiciones, sin duplicados, ambos lugares coherentes); en WhatsApp «eliminar para todos» solo dentro de la ventana que permite WhatsApp y con aprobación. Nunca borrado silencioso. Nunca inventar número de respuesta, fecha, pago, dirección o confirmación.

## 9. Plug-and-play
- `bash scripts/install-hermes.sh` desde la raíz del repo: copia este skill a `~/.hermes/skills/pecanding-context`, configura el modelo local (`lfm3` vía Ollama, provider custom) si falta, y agrega `mcp_servers.csv-tools` a `~/.hermes/config.yaml` con backup (dentro de `mcp_servers` si ya existe). Requiere: hermes instalado, `ollama pull lfm3`, y un MCP de Google Drive con tu OAuth.
- Continuidad completa entre IAs (documento portátil): `CONTINUIDAD_IA.md` en la raíz del repo, también como `references/CONTINUIDAD_IA.md` de este skill.

## 10. Computer-use en la iMac (macOS, cua-driver): setup, troubleshooting y fallbacks
- Hermes usa **cua-driver** para `computer_use`. Si falla con "session setup failed / unhandled errors in a TaskGroup":
  1. Permisos: System Settings → Privacy & Security → **Accessibility** y **Screen Recording** → permitir el binario de cua-driver. Tras dar **Screen Recording**, **cerrar sesión o reiniciar la Mac** (macOS solo aplica ese permiso tras reinicio). El primer screenshot dispara el prompt de macOS: clic en Allow.
  2. `hermes doctor` para diagnosticar; logs en `~/.hermes/logs/errors.log`. Si el error imprime el comando exacto de una dependencia faltante, ejecútalo tal cual.
  3. Verifica que el toolset esté activo: `hermes tools` → `computer_use` habilitado y que NO esté en `agent.disabled_toolsets`.
  4. `HERMES_API_TIMEOUT=1800` en `~/.hermes/.env`.
- **Fallbacks para el eje de congruencia** (no bloquearse si cua-driver no levanta):
  - **WhatsApp:** (a) `computer_use` sobre WhatsApp Web/Desktop en la iMac; (b) gateway WhatsApp de Hermes (`hermes setup gateway`, vincula el número del negocio); (c) chats exportados en Drive (`chat.txt` por clienta, carpeta compartida).
  - **Datos del formulario:** la página `whatsform.com/pecandingformulario` es el formulario **en blanco** (sólo sirve para ver los nombres de los campos). Los datos reales viven en la **hoja de Google vinculada** → léela con el MCP **gdrive**, no con el navegador.
  - **Notion:** MCP de Notion → PEDIDOS PECANDING.
- Nunca llenar/enviar el WhatsForm de un pedido real sin aprobación explícita de Diego; nunca enviar mensajes de WhatsApp sin aprobación por mensaje.

## 11. Probar lfm3-vl y/o lfm3-omni (variantes multimodales de Liquid — también gratis y locales)
- Descarga: `ollama pull lfm3-vl` y/o `ollama pull lfm3-omni` (`latest` = `:2b`; ~1.5–1.7 GB y ~2.0–2.4 GB; licencia LFM Open License v1.0; ya tienes Ollama ≥0.40.13). Verifica con `ollama list`.
- Cambiar de modelo **dentro de la sesión**: `/model lfm3-vl` o `/model lfm3-omni`. Como default permanente: `hermes config set model lfm3-vl`. Volver al de texto: `hermes config set model lfm3`.
- Contexto servido por Ollama: lfm3-vl y lfm3-omni anuncian **125K** (fichas HF: 128K VL, 32K omni) → cumplen la regla de Hermes de ≥64K. Si aun así Hermes rechaza el modelo, crea un Modelfile con `FROM lfm3-vl` + `PARAMETER num_ctx 65536` y `ollama create lfm3-vl-64k -f Modelfile`, y usa ese nombre.
- Qué aportan en pecanding:
  - **lfm3-vl (visión, con thinking)**: leer las fotos de las clientas (foto referencia / comestible / toppers), comparar diseño vs. referencia, leer capturas de pantalla de WhatsApp o del formulario enviadas como imagen. En Hermes adjunta la imagen con `@ruta/al/archivo.jpg` o pégala en el chat.
  - **lfm3-omni (texto+imagen+video+audio → texto/voz)**: igual que VL más notas de voz de clientas. **Ojo:** en los tags de Ollama, lfm3-omni/lfm3-audio aún no exponen entrada de audio (solo Text, Image) — pruébalo antes de depender de audio; para voz, transcribe por otra vía.
- Recomendación: dejar **`lfm3` (texto 1.7B, 256K) como default del agente con herramientas** (está post-entrenado para agentes tipo Hermes/Pi/OpenClaw y tiene tool-calling nativo con el tag de librería de Ollama; importar el GGUF de HF directo pierde el parser de herramientas). Usar **lfm3-vl** sólo para tareas con imágenes (fotos de pedidos). Memoria: cada modelo ocupa ~1–2.4 GB de RAM al cargarse; con poca RAM, `OLLAMA_KEEP_ALIVE=5m` para descargarlos entre uso y uso.
