import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [search, setSearch] = useState('')
  const [budget, setBudget] = useState(500)
  const [email, setEmail] = useState('test@gmail.com')
  const [password, setPassword] = useState('test1234')
  const [name, setName] = useState('')
  const [diet, setDiet] = useState('veg')
  const [allergens, setAllergens] = useState('none')
  const [isSignup, setIsSignup] = useState(false)
  const [user, setUser] = useState(null)
  const [cart, setCart] = useState([])
  const [msg, setMsg] = useState('')
  const [dishes, setDishes] = useState([])
  const [chatInput, setChatInput] = useState('')
  const [chatMessages, setChatMessages] = useState([
    { from: 'bot', text: 'Hi! Enna sapda virumburinga? e.g. veg dosa venum' }
  ])

  useEffect(() => {
    if (user) {
      fetch('https://twiggy-genie-backend-hxem.onrender.com/dishes')
        .then((res) => res.json())
        .then((data) => setDishes(data.dishes))
    }
  }, [user])

  const filtered = dishes
    .filter((d) =>
      d.name.toLowerCase().includes(search.toLowerCase()) &&
      d.price <= budget
    )
    .slice(0, 30)

  async function login() {
    try {
      const res = await fetch('https://twiggy-genie-backend-hxem.onrender.com/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      })
      const data = await res.json()
      if (res.ok) {
        localStorage.setItem('token', data.token)
        setUser(email)
      } else {
        setMsg(data.detail || 'Login failed ❌')
      }
    } catch {
      setMsg('Backend connect aagala ❌')
    }
  }

  async function signup() {
    try {
      const res = await fetch('https://twiggy-genie-backend-hxem.onrender.com/api/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name, email, password, diet, allergens, budget: Number(budget)
        })
      })
      const data = await res.json()
      if (res.ok) {
        localStorage.setItem('token', data.token)
        setUser(email)
      } else {
        setMsg(typeof data.detail === 'string' ? data.detail : 'Signup failed ❌')
      }
    } catch {
      setMsg('Backend connect aagala ❌')
    }
  }

  async function sendChat() {
    if (!chatInput.trim()) return
    const myMsg = chatInput
    setChatMessages((prev) => [...prev, { from: 'me', text: myMsg }])
    setChatInput('')

    try {
      const res = await fetch('https://twiggy-genie-backend-hxem.onrender.com/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer ' + localStorage.getItem('token')
        },
        body: JSON.stringify({ message: myMsg })
      })
      const data = await res.json()
      setChatMessages((prev) => [
        ...prev,
        { from: 'bot', text: data.reply || data.detail || 'Error', dishes: data.dishes || [] }
      ])
    } catch {
      setChatMessages((prev) => [...prev, { from: 'bot', text: 'Backend connect aagala ❌' }])
    }
  }

  const total = cart.reduce((sum, item) => sum + item.price, 0)

  return (
    <div className="app">
      <header>
        <h1>🍽️ Twiggy-Genie</h1>
        <p>Your Smart Restaurant Finder</p>
      </header>

      <main>
        {!user ? (
          <div>
            <h2>{isSignup ? 'Signup' : 'Login'}</h2>

            {isSignup && (
              <>
                <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Name" />
                <br /><br />
              </>
            )}

            <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" />
            <br /><br />
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" />
            <br /><br />

            {isSignup && (
              <>
                <select value={diet} onChange={(e) => setDiet(e.target.value)}>
                  <option value="veg">Veg</option>
                  <option value="non-veg">Non-Veg</option>
                </select>
                <br /><br />
                <input value={allergens} onChange={(e) => setAllergens(e.target.value)} placeholder="Allergens e.g. peanut" />
                <br /><br />
                <input type="number" value={budget} onChange={(e) => setBudget(e.target.value)} placeholder="Budget" />
                <br /><br />
              </>
            )}

            <button onClick={isSignup ? signup : login}>
              {isSignup ? 'Signup' : 'Login'}
            </button>
            <p>{msg}</p>
            <p>
              {isSignup ? 'Already account irukka? ' : 'Account illaya? '}
              <button onClick={() => { setIsSignup(!isSignup); setMsg('') }}>
                {isSignup ? 'Login' : 'Signup'}
              </button>
            </p>
          </div>
        ) : (
          <>
            <p>Welcome, {user} | 🛒 Cart: {cart.length} items | Total: ₹{total}</p>

            <h2>💬 Chat with Twiggy-Genie</h2>
            <div style={{ border: '1px solid #ccc', borderRadius: '10px', padding: '10px', maxWidth: '600px', margin: '0 auto', textAlign: 'left' }}>
              {chatMessages.map((m, i) => (
                <div key={i}>
                  <p><b>{m.from === 'me' ? 'You' : '🤖 Genie'}:</b> {m.text}</p>
                  {m.dishes && m.dishes.map((d) => (
                    <p key={d.id}>
                      🍴 {d.name} - ₹{d.price} ⭐ {d.rating}{' '}
                      <button onClick={() => setCart([...cart, d])}>Add to Cart</button>
                    </p>
                  ))}
                </div>
              ))}
              <input
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && sendChat()}
                placeholder="e.g. veg dosa venum"
                style={{ width: '70%' }}
              />{' '}
              <button onClick={sendChat}>Send</button>
            </div>

            <h2>Find Your Favourite Dish!</h2>
            <input
              type="text"
              placeholder="Search dishes... e.g. Dosa"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />

            <div className="budget">
              <h3>Your Budget: ₹{budget}</h3>
              <input type="range" min="50" max="500" step="50" value={budget}
                onChange={(e) => setBudget(Number(e.target.value))} />
            </div>

            <div className="restaurants">
              {filtered.map((d) => (
                <div className="card" key={d.id}>
                  <h3>🍴 {d.name}</h3>
                  <p>{d.veg_type === 'veg' ? '🟢 Veg' : '🔴 Non-Veg'} | ⭐ {d.rating}</p>
                  <p>Price: ₹{d.price}</p>
                  <button onClick={() => setCart([...cart, d])}>Add to Cart</button>
                </div>
              ))}
              {filtered.length === 0 && <p>No dishes found. Loading illa budget kammi.</p>}
            </div>

            <h2>🛒 Your Cart</h2>
            {cart.length === 0 && <p>Cart empty</p>}
            {cart.map((item, i) => (
              <p key={i}>
                {item.name} - ₹{item.price}{' '}
                <button onClick={() => setCart(cart.filter((_, x) => x !== i))}>Remove</button>
              </p>
            ))}
            {cart.length > 0 && <h3>Total: ₹{total}</h3>}
          </>
        )}
      </main>
    </div>
  )
}

export default App
