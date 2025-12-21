import { useState, useEffect } from 'react'
import { fetchCompanyData, generateReport } from '../api/api'
import Loading from './Loading'

export default function CompanyDetails({ company, onClose }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [generatingReport, setGeneratingReport] = useState(false)

  useEffect(() => {
    if (company) {
      loadCompanyData()
    }
  }, [company])

  const loadCompanyData = async () => {
    try {
      setLoading(true)
      setError(null)
      const companyData = await fetchCompanyData(company)
      setData(companyData)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleGenerateReport = async () => {
    try {
      setGeneratingReport(true)
      const reportBlobData = await generateReport(company)

      // Auto-download the PDF
      const url = window.URL.createObjectURL(reportBlobData)
      const a = document.createElement('a')
      a.href = url
      a.download = `${company}_analysis_report.pdf`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)

      // Show success message
      alert(`✅ PDF report for ${company} has been downloaded successfully!`)
    } catch (err) {
      alert('❌ Failed to generate report. Please ensure the backend is running and try again.')
      console.error('Report generation error:', err)
    } finally {
      setGeneratingReport(false)
    }
  }

  if (!company) return null

  return (
    <div className="company-details">
      <div className="company-header">
        <h2>{company.toUpperCase()}</h2>
        <button onClick={onClose} className="close-btn" title="Close">✕</button>
      </div>

      <div className="company-content">
        <p><strong>Company:</strong> {company}</p>
        <p><strong>Status:</strong> {loading ? 'Loading data...' : error ? `Error: ${error}` : data ? 'Data loaded' : 'No data available'}</p>

        {loading && <Loading message="Fetching company data..." />}

        {error && (
          <div className="error">
            <h4>Error Loading Data</h4>
            <p>{error}</p>
            <button onClick={loadCompanyData} className="retry-btn">Retry</button>
          </div>
        )}

        {data && (
          <>
            <div className="section">
              <h3>Company Identity</h3>
              {(() => {
                try {
                  return data.identity ? (
                    <div>
                      <p><strong>Summary:</strong> {data.identity?.summary || 'N/A'}</p>
                      <p><strong>Founded:</strong> {data.identity?.founded || 'N/A'}</p>
                      <p><strong>Headquarters:</strong> {data.identity?.headquarters || 'N/A'}</p>
                      <p><strong>Industry:</strong> {data.identity?.industry || 'N/A'}</p>
                      <p><strong>Key People:</strong> {data.identity?.key_people || 'N/A'}</p>
                    </div>
                  ) : <p>No identity data available</p>;
                } catch (err) {
                  return <p>Error loading identity data</p>;
                }
              })()}
            </div>

            <div className="section">
              <h3>Financials</h3>
              {(() => {
                try {
                  return data.financials?.financials ? (
                    <div>
                      <h4>Income Statement (Last 3 Years)</h4>
                      {Object.entries(data.financials.financials.income_statement || {}).slice(-3).map(([year, values]) => (
                        <div key={year} className="financial-year">
                          <h5>{year}</h5>
                          <ul>
                            <li>Revenue: {values?.revenue ? values.revenue.toLocaleString() : 'N/A'}</li>
                            <li>Gross Profit: {values?.gross_profit ? values.gross_profit.toLocaleString() : 'N/A'}</li>
                            <li>EBITDA: {values?.ebitda ? values.ebitda.toLocaleString() : 'N/A'}</li>
                            <li>Net Income: {values?.net_income ? values.net_income.toLocaleString() : 'N/A'}</li>
                            <li>R&D Expense: {values?.r_and_d_expense ? values.r_and_d_expense.toLocaleString() : 'N/A'}</li>
                          </ul>
                        </div>
                      ))}
                      <h4>Balance Sheet (Last 3 Years)</h4>
                      {Object.entries(data.financials.financials.balance_sheet || {}).slice(-3).map(([year, values]) => (
                        <div key={year} className="financial-year">
                          <h5>{year}</h5>
                          <ul>
                            <li>Total Assets: {values?.total_assets ? values.total_assets.toLocaleString() : 'N/A'}</li>
                            <li>Total Liabilities: {values?.total_liabilities ? values.total_liabilities.toLocaleString() : 'N/A'}</li>
                            <li>Cash & Equivalents: {values?.cash_and_equivalents ? values.cash_and_equivalents.toLocaleString() : 'N/A'}</li>
                            <li>Shareholders Equity: {values?.shareholders_equity ? values.shareholders_equity.toLocaleString() : 'N/A'}</li>
                          </ul>
                        </div>
                      ))}
                      <h4>Cash Flow (Last 3 Years)</h4>
                      {Object.entries(data.financials.financials.cash_flow || {}).slice(-3).map(([year, values]) => (
                        <div key={year} className="financial-year">
                          <h5>{year}</h5>
                          <ul>
                            <li>Operating Cash Flow: {values?.operating_cash_flow ? values.operating_cash_flow.toLocaleString() : 'N/A'}</li>
                            <li>Free Cash Flow: {values?.free_cash_flow ? values.free_cash_flow.toLocaleString() : 'N/A'}</li>
                            <li>Capital Expenditure: {values?.capital_expenditure ? values.capital_expenditure.toLocaleString() : 'N/A'}</li>
                          </ul>
                        </div>
                      ))}
                    </div>
                  ) : <p>No financial data available</p>;
                } catch (err) {
                  return <p>Error loading financial data</p>;
                }
              })()}
            </div>

            <div className="section">
              <h3>Market Data</h3>
              {(() => {
                try {
                  return data.market_data ? (
                    <div>
                      <p><strong>Ticker:</strong> {data.market_data.ticker_info?.ticker || 'N/A'}</p>
                      <p><strong>Volatility:</strong> {typeof data.market_data.risk_metrics?.annualized_volatility === 'number' ? data.market_data.risk_metrics.annualized_volatility.toFixed(2) : 'N/A'}%</p>
                      <p><strong>Max Drawdown:</strong> {typeof data.market_data.risk_metrics?.max_drawdown === 'number' ? data.market_data.risk_metrics.max_drawdown.toFixed(2) : 'N/A'}%</p>
                      <p><strong>Avg Volume (30d):</strong> {data.market_data.trading_activity?.avg_volume_30d?.toLocaleString() || 'N/A'}</p>
                      <p><strong>Avg Volume (90d):</strong> {data.market_data.trading_activity?.avg_volume_90d?.toLocaleString() || 'N/A'}</p>
                      {data.market_data.prices && data.market_data.prices.length > 0 && (
                        <>
                          <h4>Recent Prices (Last 5 Days)</h4>
                          <ul>
                            {data.market_data.prices.slice(-5).map((price, i) => (
                              <li key={i}>
                                {price.date}: Open {typeof price.open === 'number' ? price.open.toFixed(2) : 'N/A'}, High {typeof price.high === 'number' ? price.high.toFixed(2) : 'N/A'}, Low {typeof price.low === 'number' ? price.low.toFixed(2) : 'N/A'}, Close {typeof price.close === 'number' ? price.close.toFixed(2) : 'N/A'}, Volume {typeof price.volume === 'number' ? price.volume.toLocaleString() : 'N/A'}
                              </li>
                            ))}
                          </ul>
                        </>
                      )}
                    </div>
                  ) : <p>No market data available</p>;
                } catch (err) {
                  return <p>Error loading market data</p>;
                }
              })()}
            </div>

            <div className="section">
              <h3>📰 Recent News</h3>
              {(() => {
                try {
                  return data.news?.articles && data.news.articles.length > 0 ? (
                    <div>
                      <p>🗞️ {data.news.article_count || data.news.articles.length} articles in the last {data.news.time_window_days || 30} days</p>
                      <div className="news-list">
                        {data.news.articles.slice(0, 10).map((article, i) => (
                          <div key={i} className="news-item">
                            <h4>
                              <a href={article.url} target="_blank" rel="noopener noreferrer">
                                📰 {article.title || 'No title'}
                              </a>
                            </h4>
                            <p>{article.description || 'No description'}</p>
                            <small>📅 {article.published_at ? new Date(article.published_at).toLocaleString() : 'Unknown date'} | {article.source || 'Unknown source'}</small>
                          </div>
                        ))}
                      </div>
                    </div>
                  ) : <p>📰 No news data available</p>;
                } catch (err) {
                  return <p>❌ Error loading news data</p>;
                }
              })()}
            </div>

            <button onClick={handleGenerateReport} disabled={generatingReport} className="generate-report-btn">
              {generatingReport ? (
                <>
                  <Loading message="Generating PDF..." />
                  <span style={{marginLeft: '10px'}}>Creating professional report...</span>
                </>
              ) : (
                <>
                  Download PDF Report
                  <span style={{fontSize: '0.9em', opacity: 0.8, marginLeft: '8px'}}>
                    (Auto-downloads when ready)
                  </span>
                </>
              )}
            </button>
          </>
        )}

        {!loading && !error && !data && (
          <div className="section">
            <p>No company data available. The backend may not be running or the company data is not cached.</p>
            <button onClick={loadCompanyData} className="retry-btn">Retry Loading</button>
          </div>
        )}
      </div>
    </div>
  )
}