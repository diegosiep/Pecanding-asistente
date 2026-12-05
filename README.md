# Pecanding-asistente

AI agents for pecanding (pastelería, CDMX).

- `csv-data-analyst/` — conversational data analyst over CSV files in Google Drive
  (Mistral Agents SDK; also exposed as an MCP server for Hermes Agent; runs free locally
  with Ollama + Liquid LFM, or as a Mistral-managed deployment). See `csv-data-analyst/README.md`.
- `skills/pecanding-context/` — Agent Skills package with the full pecanding ops context,
  including the WhatsApp–Drive–Notion consistency rules and computer-use (screen sharing) rules.
  Also registered in Mistral Studio as skill `pecanding-context`.
- `CONTINUIDAD_IA.md` — portable continuity document (transfer full context between AIs);
  also shipped inside the skill as `references/CONTINUIDAD_IA.md`.
- `scripts/install-hermes.sh` — plug-and-play installer for Hermes (skill + local model + MCP wiring).
