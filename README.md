
**Project Overview**

This repository contains an experimental investment assistant application. The main Python package is under `src/` and contains the core components: data models, managers (working), and API endpoints (work in progress).

**Status**

- **Managers**: Implemented and functional — these are the primary runnable pieces for examples and local testing.
- **API / Endpoints**: Partially scaffolded but not finished.

**`src` structure**

- `src/main.py`: Application entry point.
- `src/datamodels/`: Domain datamodels and helpers.
- `src/managers/`: Core manager modules (ready):
	- `llm_agent.py` — LLM interaction and orchestration logic.
	- `rag_manager.py` — Retrieval-augmented generation manager.
	- `sql_manager.py` — SQL helpers and query execution support.
- `src/endpoints/`: API route definitions and agent interface (incomplete).
- `src/prompts/`: Jinja templates for prompt construction used by the managers.

These modules are designed to be used programmatically or via the simple example runners included in `src/managers`.

**Running the examples**

Run examples from the project root. For the simple example runners in `src/managers` use the following command (run from the repository root):

```
uv run -m src.managers.file
````

Notes:
- The command above assumes you have the `uv` runner available in your environment. If you do not, you can run modules with Python directly:

```
python -m src.managers.file
````

- Ensure your virtual environment has the project's dependencies installed before running.

**How to explore the managers**

- Open `src/managers/llm_agent.py` to see how LLM requests are composed and handled.
- Open `src/managers/rag_manager.py` to review retrieval and context assembly.
- Open `src/managers/sql_manager.py` for database interaction examples.

**Next steps / Tips**

- Finishing the route handlers under `src/endpoints/` and wiring them into a server in `src/main.py`.
- Add frontend.
- Annotate Notebooks
- For quick experimentation, run the manager example modules directly as shown above.
