import { Fragment, useCallback, useEffect, useState } from "react";

const fmt = (iso) => (iso ? new Date(iso).toLocaleString() : "never");

async function getJson(url) {
  const res = await fetch(url);
  return res.json();
}

export default function App() {
  const [status, setStatus] = useState(null);
  const [replies, setReplies] = useState([]);
  const [runs, setRuns] = useState([]);
  const [template, setTemplate] = useState("");
  const [running, setRunning] = useState(false);
  const [message, setMessage] = useState(null);
  const [openId, setOpenId] = useState(null);

  const load = useCallback(async () => {
    try {
      const [s, r, ru, t] = await Promise.all([
        getJson("/api/status"),
        getJson("/api/replies"),
        getJson("/api/runs"),
        getJson("/api/template"),
      ]);
      setStatus(s);
      setReplies(r);
      setRuns(ru);
      setTemplate(t.template);
    } catch {
      setStatus({ unreachable: true });
    }
  }, []);

  useEffect(() => {
    load();
    const id = setInterval(load, 15000);
    return () => clearInterval(id);
  }, [load]);

  const runNow = async () => {
    setRunning(true);
    setMessage(null);
    try {
      const res = await fetch("/api/run", { method: "POST" });
      const body = await res.json();
      setMessage(
        res.ok
          ? { ok: true, text: `Run complete: ${body.replied} ticket(s) auto-replied to.` }
          : { ok: false, text: body.error }
      );
    } catch (e) {
      setMessage({ ok: false, text: String(e) });
    }
    setRunning(false);
    load();
  };

  if (!status) return <p className="muted pad">Loading…</p>;

  if (status.unreachable)
    return (
      <main>
        <h1>Zimyo Auto-Reply Agent</h1>
        <div className="banner error">
          Cannot reach the API on port 8000. Start it with <code>python3 api.py</code> in{" "}
          <code>zimyo-agent/</code>.
        </div>
      </main>
    );

  const lastRun = status.last_run;

  return (
    <main>
      <header>
        <div>
          <h1>Zimyo Auto-Reply Agent</h1>
          <p className="muted">First-reply automation for Zimyo Service Desk tickets</p>
        </div>
        <button onClick={runNow} disabled={running || !status.configured}>
          {running ? "Running…" : "Run now"}
        </button>
      </header>

      {!status.configured && (
        <div className="banner error">
          <strong>Not configured.</strong> {status.error}
          <br />
          Set <code>DEMO_MODE=1</code> to try the agent with sample tickets.
        </div>
      )}
      {status.demo_mode && (
        <div className="banner warn">
          Demo mode: sample tickets are used and no replies are sent to Zimyo.
        </div>
      )}
      {message && <div className={`banner ${message.ok ? "ok" : "error"}`}>{message.text}</div>}

      <section className="cards">
        <div className="card">
          <span className="label">Replies sent</span>
          <span className="value">{status.total_replied ?? 0}</span>
        </div>
        <div className="card">
          <span className="label">Polling runs</span>
          <span className="value">{status.total_runs ?? 0}</span>
        </div>
        <div className="card">
          <span className="label">Last run</span>
          <span className="value small">{fmt(lastRun?.finished_at)}</span>
          {lastRun?.error && <span className="err">Failed: {lastRun.error}</span>}
        </div>
        <div className="card">
          <span className="label">Watching statuses</span>
          <span className="value small">{(status.watched_statuses || []).join(", ")}</span>
        </div>
      </section>

      <section>
        <h2>Auto-replies sent</h2>
        {replies.length === 0 ? (
          <p className="muted">No replies sent yet. Click “Run now” to poll for tickets.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Ticket</th>
                <th>Subject</th>
                <th>Customer</th>
                <th>Replied at</th>
              </tr>
            </thead>
            <tbody>
              {replies.map((r) => (
                <Fragment key={r.ticket_id}>
                  <tr
                    className="clickable"
                    onClick={() => setOpenId(openId === r.ticket_id ? null : r.ticket_id)}
                  >
                    <td>#{r.ticket_id}</td>
                    <td>{r.subject}</td>
                    <td>{r.customer_name}</td>
                    <td>{fmt(r.replied_at)}</td>
                  </tr>
                  {openId === r.ticket_id && (
                    <tr className="message-row">
                      <td colSpan={4}>
                        <pre>{r.message}</pre>
                      </td>
                    </tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <div className="two-col">
        <section>
          <h2>Run history</h2>
          {runs.length === 0 ? (
            <p className="muted">No runs yet.</p>
          ) : (
            <ul className="runs">
              {runs.slice(0, 10).map((r, i) => (
                <li key={i}>
                  <span className={`dot ${r.error ? "bad" : "good"}`} />
                  <span>{fmt(r.finished_at)}</span>
                  <span className="muted">{r.error ? r.error : `${r.replied} replied`}</span>
                </li>
              ))}
            </ul>
          )}
        </section>
        <section>
          <h2>Reply template</h2>
          <pre className="template">{template}</pre>
          <p className="muted">Edit in reply_templates.py</p>
        </section>
      </div>
    </main>
  );
}
