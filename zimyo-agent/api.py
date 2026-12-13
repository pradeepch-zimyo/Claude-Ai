import os

from flask import Flask, jsonify

app = Flask(__name__)

_import_error = None
try:
    import poller
    from config import Config
    from reply_templates import DEFAULT_FIRST_REPLY_TEMPLATE
    from state_store import StateStore
except RuntimeError as exc:
    _import_error = str(exc)


def _state():
    return StateStore(Config.state_file_path)


@app.get("/api/status")
def status():
    if _import_error:
        return jsonify(configured=False, demo_mode=False, error=_import_error)
    state = _state()
    last_run = state.runs[-1] if state.runs else None
    return jsonify(
        configured=True,
        demo_mode=Config.demo_mode,
        total_replied=len(state.replies),
        total_runs=len(state.runs),
        last_run=last_run,
        watched_statuses=Config.new_ticket_statuses,
    )


@app.get("/api/replies")
def replies():
    if _import_error:
        return jsonify([])
    return jsonify(list(reversed(_state().replies)))


@app.get("/api/runs")
def runs():
    if _import_error:
        return jsonify([])
    return jsonify(list(reversed(_state().runs)))


@app.get("/api/template")
def template():
    if _import_error:
        return jsonify(template="")
    return jsonify(template=DEFAULT_FIRST_REPLY_TEMPLATE)


@app.post("/api/run")
def run():
    if _import_error:
        return jsonify(error=_import_error), 400
    try:
        replied = poller.run_once()
    except Exception as exc:
        return jsonify(error=str(exc)), 502
    return jsonify(replied=replied)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("API_PORT", "8000")))
