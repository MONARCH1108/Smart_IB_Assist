import { useEffect, useState } from 'react'
import { fetchCompanies } from '../api/api'
import Loading from './Loading'

export default function Sidebar({ onSelectCompany }) {
  const [companies, setCompanies] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadCompanies()
  }, [])

  const loadCompanies = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await fetchCompanies()
      setCompanies(data.companies)
    } catch (err) {
      setError('Failed to load companies')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="sidebar">
      <h3>🏢 Companies</h3>
      {loading && <Loading message="Loading companies..." />}
      {error && (
        <div className="error">
          <p>{error}</p>
          <button onClick={loadCompanies} className="retry-btn">🔄 Retry</button>
        </div>
      )}
      {!loading && !error && companies.map(c => (
        <button
          key={c}
          onClick={() => onSelectCompany(c)}
          className="company-btn"
        >
          {c.charAt(0).toUpperCase() + c.slice(1)}
        </button>
      ))}
    </div>
  )
}
