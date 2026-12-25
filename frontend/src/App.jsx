import { useEffect, useState } from 'react'
import { api } from './api.js'

export default function App() {
  const [page, setPage] = useState('home')
  const [user, setUser] = useState(null)

  useEffect(() => { api('/me').then(setUser).catch(() => setUser(null)) }, [])

  function logout() { localStorage.removeItem('token'); setUser(null); setPage('home') }

  return (
    <>
      <header>
        <button className="brand" onClick={() => setPage('home')}>Campus Lost and Found</button>
        <nav>
          {user ? (
            <>
              <button onClick={() => setPage('post')}>Post an item</button>
              <span>{user.name}</span>
              <button onClick={logout}>Log out</button>
            </>
          ) : (
            <button onClick={() => setPage('login')}>Log in</button>
          )}
        </nav>
      </header>
      <main>
        {page === 'home' && <Home />}
        {page === 'login' && <Login onDone={(u) => { setUser(u); setPage('home') }} />}
        {page === 'post' && <PostItem onDone={() => setPage('home')} />}
      </main>
    </>
  )
}

function Home() {
  const [items, setItems] = useState([])
  const [q, setQ] = useState('')
  const [type, setType] = useState('')

  useEffect(() => {
    api(`/items?q=${encodeURIComponent(q)}&type=${type}`).then(setItems).catch(() => setItems([]))
  }, [q, type])

  return (
    <>
      <div className="filters">
        <input placeholder="Search items" value={q} onChange={(e) => setQ(e.target.value)} />
        <select value={type} onChange={(e) => setType(e.target.value)}>
          <option value="">Lost and found</option>
          <option value="lost">Lost only</option>
          <option value="found">Found only</option>
        </select>
      </div>
      {items.length === 0 && <p className="empty">No items yet. Post one to get started.</p>}
      <ul className="items">
        {items.map((i) => (
          <li key={i.id} className={i.type}>
            <span className="tag">{i.type === 'lost' ? 'Lost' : 'Found'}</span>
            <h3>{i.title}</h3>
            <p>{i.description}</p>
            <small>{i.category}, {i.place}, {i.event_date}</small>
          </li>
        ))}
      </ul>
    </>
  )
}

function Login({ onDone }) {
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  async function submit(e) {
    e.preventDefault()
    try {
      const { token } = await api('/' + mode, { method: 'POST', body: form })
      localStorage.setItem('token', token)
      onDone(await api('/me'))
    } catch (err) { setError(err.message) }
  }

  return (
    <form className="card" onSubmit={submit}>
      <h2>{mode === 'login' ? 'Log in' : 'Create an account'}</h2>
      {mode === 'register' && <label>Name<input value={form.name} onChange={set('name')} required /></label>}
      <label>Krirk email<input type="email" value={form.email} onChange={set('email')} required /></label>
      <label>Password<input type="password" value={form.password} onChange={set('password')} required /></label>
      {error && <p className="error">{error}</p>}
      <button type="submit">{mode === 'login' ? 'Log in' : 'Create account'}</button>
      <button type="button" className="link" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
        {mode === 'login' ? 'New here? Create an account' : 'Have an account? Log in'}
      </button>
    </form>
  )
}

function PostItem({ onDone }) {
  const [opts, setOpts] = useState({ categories: [], places: [] })
  const [form, setForm] = useState({ type: 'lost', title: '', category: '', description: '', place: '', event_date: '', check_question: '', private_detail: '' })
  const [error, setError] = useState('')
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  useEffect(() => { api('/options').then(setOpts) }, [])

  async function submit(e) {
    e.preventDefault()
    try {
      await api('/items', { method: 'POST', body: form })
      onDone()
    } catch (err) { setError(err.message) }
  }

  return (
    <form className="card" onSubmit={submit}>
      <h2>Post an item</h2>
      <label>I
        <select value={form.type} onChange={set('type')}>
          <option value="lost">lost something</option>
          <option value="found">found something</option>
        </select>
      </label>
      <label>Title<input value={form.title} onChange={set('title')} required /></label>
      <label>Category
        <select value={form.category} onChange={set('category')} required>
          <option value="">Choose</option>
          {opts.categories.map((c) => <option key={c}>{c}</option>)}
        </select>
      </label>
      <label>Place
        <select value={form.place} onChange={set('place')} required>
          <option value="">Choose</option>
          {opts.places.map((p) => <option key={p}>{p}</option>)}
        </select>
      </label>
      <label>Date<input type="date" value={form.event_date} onChange={set('event_date')} required /></label>
      <label>Description<textarea value={form.description} onChange={set('description')} required /></label>
      {form.type === 'found' && (
        <>
          <label>Check question for the owner<input value={form.check_question} onChange={set('check_question')} placeholder="What colour is the phone case?" required /></label>
          <label>Answer (only staff see this)<input value={form.private_detail} onChange={set('private_detail')} required /></label>
        </>
      )}
      {error && <p className="error">{error}</p>}
      <button type="submit">Post item</button>
    </form>
  )
}
