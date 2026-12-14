# Coding Agent Avanzado

Sistema multiagente de coding assistant: un agente principal que coordina 5 subagentes
especializados (Explorer, Researcher, Implementer, Tester, Reviewer), con RAG propio,
memoria persistente de proyecto, políticas de seguridad configurables y observabilidad —
sin frameworks de orquestación (LangChain/LangGraph/CrewAI/AutoGen).

Documentación completa en [`docs/`](docs/):
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — arquitectura y estado compartido.
- [`docs/RAG.md`](docs/RAG.md) — fuentes, chunking, embeddings, almacenamiento.
- [`docs/USE_CASE.md`](docs/USE_CASE.md) — caso de uso y criterio de éxito.
- [`docs/EVIDENCE.md`](docs/EVIDENCE.md) — tareas ejecutadas y qué se observa.
- [`docs/REFLECTION.md`](docs/REFLECTION.md) — qué funcionó, qué falló, mejoras.

## Instalación

Requiere Python 3.9+.

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt` fija las versiones con las que se probó el sistema. En particular,
`langfuse` está fijado en la 3.7.0: el wrapper de `agent/observability.py` usa la API de la
versión 3 del SDK (`start_as_current_span` / `start_as_current_generation`).

## Configuración

1. Copiá `.env.example` a `.env` y completá:
   ```
   ANTHROPIC_API_KEY=...
   ANTHROPIC_MODEL=claude-sonnet-5
   TAVILY_API_KEY=...
   # Opcionales — sin esto, la observabilidad sigue funcionando en modo local (ver abajo)
   LANGFUSE_PUBLIC_KEY=pk-lf-...
   LANGFUSE_SECRET_KEY=sk-lf-...
   LANGFUSE_HOST=https://us.cloud.langfuse.com   # la región donde está el proyecto
   ```
2. Cloná el proyecto sobre el que va a trabajar el agente (el "caso de uso") y apuntá
   `workspace:` en [`agent.config.yaml`](agent.config.yaml) a esa carpeta (relativo a la raíz
   de este repo). Por default apunta a `../flask-class`, es decir, una carpeta hermana:
   ```bash
   cd ..
   git clone https://github.com/sencina/flask-class.git
   cd flask-class
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt pytest
   ```
   El proyecto necesita su propio venv con `pytest` instalado: el Tester corre los tests
   ahí adentro, y `pip install` requiere aprobación manual según `agent.config.yaml`.
3. El índice del RAG ya viene generado en `agent/rag/store/`. Solo hay que regenerarlo si
   cambia `rag_corpus/`:
   ```bash
   cd agent
   python rag/ingest.py
   ```

## Ejecución

Modo conversación interactivo:
```bash
cd agent
python main_agent.py
```
Te va a preguntar si querés activar **plan mode** (el agente propone un plan y espera tu
aprobación antes de tocar nada) y **supervisión** (te pide confirmar cada acción que no sea
de solo lectura). Podés escribir `off` en cualquier momento para desactivar ambos.

Scripts de demostración (no interactivos, pensados para las pruebas del TP). Se pueden
correr desde la raíz del repo, como abajo, o desde `agent/` con `python ../scripts/<nombre>.py`:
```bash
python scripts/run_feature_task.py     # Test 4: caso de uso completo (usa la API)
python scripts/run_reviewer_only.py    # Termina el Test 4 sin rehacer los otros 4 subagentes (usa la API)
python scripts/run_rag_test.py         # Test 1: RAG con citas de fuentes (usa la API)
python scripts/run_memory_test.py      # Test 2: memoria persistente entre sesiones (usa la API)
python scripts/run_loop_guard_test.py  # Test 3: detección de loops (NO usa la API)
python scripts/run_explorer_test.py    # Solo el Explorer, para una traza corta de observabilidad (usa la API)
```

La corrida completa más reciente (Tarea 6 de `docs/EVIDENCE.md`) se hizo con el modo
interactivo, guardando la salida de la terminal:
```bash
cd agent
python -u main_agent.py 2>&1 | tee ../docs/evidence/demo_trazabilidad.txt
```

## Tests locales (no usan la API de Anthropic)

`agent/tests/` tiene 43 tests de `pytest` sobre `policy.py`, `state.py`, `memory.py`,
`context.py`, `execution.py`, `tools.py` y `rag/retrieve.py` — ninguno llama a `messages.create` (el
retrieval del RAG corre 100% local con `sentence-transformers`, y las llamadas al modelo
en `context.py` se reemplazan por un stub). Se pueden correr todas las veces que haga
falta sin gastar crédito:
```bash
cd agent
python -m pytest tests/ -v
```

## Políticas del agente

Ver [`agent.config.yaml`](agent.config.yaml): qué no se puede leer/escribir, qué comandos
están prohibidos, y cuáles requieren aprobación manual. Se valida antes de cada tool call
en `agent/policy.py` + `agent/execution.py`.

## Observabilidad

Si `LANGFUSE_PUBLIC_KEY`/`LANGFUSE_SECRET_KEY` no están configuradas, el sistema sigue
funcionando normalmente y deja un log local en `logs/observability.jsonl` (modelo, tokens,
latencia, costo estimado por cada llamada al LLM). Con las keys configuradas (cuenta
gratuita en [cloud.langfuse.com](https://cloud.langfuse.com)), además se envían trazas
completas a la UI de Langfuse. `LANGFUSE_HOST` tiene que apuntar a la región donde se creó
el proyecto (por ejemplo `https://us.cloud.langfuse.com`); si falta, el SDK usa la región por
defecto y las trazas se rechazan con `401`. Capturas de una traza completa en
[`docs/EVIDENCE.md`](docs/EVIDENCE.md#observabilidad--trazas-en-langfuse).
