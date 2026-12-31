import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...options.headers },
  })
  const data = await response.json()
  if (!response.ok) {
    throw new Error(typeof data.detail === 'string' ? data.detail : 'Request could not be completed.')
  }
  return data
}

const post = (path, body) => api(path, {
  method: 'POST', ...(body ? { body: JSON.stringify(body) } : {}),
})
const example = 'Summarize the project launch notes, progress, and risks into a brief.'
const label = (state) => state.replaceAll('_', ' ')

function App() {
  const [history, setHistory] = useState([])
  const [documents, setDocuments] = useState([])
  const [selected, setSelected] = useState(null)
  const [instruction, setInstruction] = useState(example)
  const [tab, setTab] = useState('workflow')
  const [title, setTitle] = useState('')
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [mode, setMode] = useState(null)

  useEffect(() => {
    Promise.all([api('/health'), api('/workflows'), api('/documents')])
      .then(([health, flows, docs]) => {
        setMode(health.demo_mode ? 'Local demo' : 'Groq inference')
        setHistory(flows)
        setDocuments(docs)
      }).catch(() => setError('Cannot reach the backend. Start FastAPI on port 8000.'))
  }, [])

  async function run(action) {
    setBusy(true)
    setError('')
    try { await action() } catch (err) { setError(err.message) } finally { setBusy(false) }
  }
  function update(flow) {
    setSelected(flow)
    setHistory((old) => [flow, ...old.filter((item) => item.id !== flow.id)])
  }
  function create(event) {
    event.preventDefault()
    run(async () => update(await post('/workflows', { instruction })))
  }
  function resolve(action) {
    run(async () => update(await post('/workflows/' + selected.id + '/' + action)))
  }
  function addNote(event) {
    event.preventDefault()
    run(async () => {
      const doc = await post('/documents', { title, text })
      setDocuments((old) => [...old, doc])
      setTitle('')
      setText('')
    })
  }

  return (
    <div className="shell">
      <aside>
        <div className="brand"><span className="mark">A</span><div><strong>AgentFlow AI</strong><small>Workflow workspace</small></div></div>
        <nav aria-label="Workspace">
          <button className={tab === 'workflow' ? 'active' : ''} onClick={() => setTab('workflow')}>Workflows</button>
          <button className={tab === 'notes' ? 'active' : ''} onClick={() => setTab('notes')}>Project notes</button>
        </nav>
        <div className="history">
          <h3>Recent workflows</h3>
          {history.length === 0 && <p className="muted">No workflows yet.</p>}
          {history.map((flow) => <button key={flow.id} className="history-item"
            onClick={() => { setSelected(flow); setTab('workflow'); setError('') }}>
            <span>{flow.instruction}</span><small>{label(flow.state)}</small>
          </button>)}
        </div>
      </aside>
      <main>
        <header><div><div className="eyebrow">Agent workspace</div><h1>{tab === 'workflow' ? 'Workflow console' : 'Project notes'}</h1></div>
          {mode && <span className="mode">{mode}</span>}</header>
        {error && <div role="alert" className="alert">{error}</div>}
        {tab === 'workflow' ? <>
          <section className="card">
            <h2>New instruction</h2>
            <p className="muted">Describe the brief you want the agents to prepare from your notes.</p>
            <form onSubmit={create}>
              <label htmlFor="instruction">Task instruction</label>
              <textarea id="instruction" required maxLength={4000} value={instruction} onChange={(e) => setInstruction(e.target.value)} />
              <button className="primary" disabled={busy || !instruction.trim()}>Generate plan</button>
            </form>
          </section>
          {selected && <section className="card">
            <div className="section-head"><h2>Workflow details</h2><span className="badge">{label(selected.state)}</span></div>
            <p>{selected.instruction}</p>
            <h3>Proposed steps</h3>
            <ol className="steps">{selected.plan.steps.map((step) =>
              <li key={step.type}><strong>{step.type}</strong><span>{step.description}</span></li>)}</ol>
            {selected.state === 'awaiting_approval' && <div className="actions">
              <button className="primary" disabled={busy} onClick={() => resolve('approve')}>Approve and run</button>
              <button disabled={busy} onClick={() => resolve('reject')}>Reject</button>
            </div>}
            {selected.error && <p role="alert" className="alert">{selected.error}</p>}
            {selected.result && <div className="result">
              <h3>Structured brief</h3><p>{selected.result.summary}</p>
              <h3>Key points</h3><ul>{selected.result.key_points.map((point, i) => <li key={i}>{point}</li>)}</ul>
              <h3>Sources</h3><ul>{selected.result.source_ids.map((id) =>
                <li key={id}>{documents.find((doc) => doc.id === id)?.title || id}</li>)}</ul>
            </div>}
          </section>}
        </> : <>
          <section className="card"><h2>Add a note</h2>
            <form onSubmit={addNote}>
              <label htmlFor="title">Title</label><input id="title" required maxLength={200} value={title} onChange={(e) => setTitle(e.target.value)} />
              <label htmlFor="text">Note text</label><textarea id="text" required maxLength={20000} value={text} onChange={(e) => setText(e.target.value)} />
              <button className="primary" disabled={busy || !title.trim() || !text.trim()}>Save note</button>
            </form>
          </section>
          <section className="card"><h2>Available notes</h2>{documents.map((doc) =>
            <article className="note" key={doc.id}><h3>{doc.title}</h3><p>{doc.text}</p></article>)}</section>
        </>}
      </main>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App />)
