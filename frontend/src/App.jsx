import { useState } from 'react'

function App() {
  const [query, setQuery] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleQuerySubmit = async () => {
    if (!query.trim()) {
      setError("Please enter a query (e.g., '10 USD to INR')")
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      // calling the new /query endpoint
      const response = await fetch('http://localhost:8000/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Query failed. Try something like "10 USD to INR"')
      }
      
      setResult(data)
      
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  // help user submit with enter key
  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      handleQuerySubmit()
    }
  }

  return (
    <div className="converter-container">
      <h1>Exchange</h1>
      
      <div className="input-field">
        <label className="label">Your Query</label>
        <textarea 
          value={query} 
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="e.g. 10 usd to inr..."
          autoFocus
        />
      </div>

      <button onClick={handleQuerySubmit} disabled={loading}>
        {loading ? 'Asking...' : 'Convert'}
      </button>

      <div className="result-box">
        {error ? (
          <span className="error-text">{error}</span>
        ) : result ? (
          <div className="result-content">
            <span className="result-text">
              {result.amount} {result.from} = {result.result} {result.to}
            </span>
            <div style={{fontSize: '0.8em', color: '#666', marginTop: '5px'}}>
              Rate: 1 {result.from} = {result.rate} {result.to}
            </div>
          </div>
        ) : (
          <span style={{color: '#888'}}>Type something like "50 eur to usd"</span>
        )}
      </div>

      <footer className="footer">
        build by MOHIT.
      </footer>
    </div>
  )
}

export default App
