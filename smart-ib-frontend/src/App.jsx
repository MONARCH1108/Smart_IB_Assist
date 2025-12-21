import { useState } from 'react'
import Header from './components/Header'
import Sidebar from './components/Sidebar'
import Chat from './components/Chat'
import Reports from './components/Reports'
import CompanyDetails from './components/CompanyDetails'

export default function App() {
  const [selectedCompany, setSelectedCompany] = useState(null)

  const handleSelectCompany = (company) => {
    setSelectedCompany(company)
  }

  return (
    <div className="app">
      <Header />
      <div className="layout">
        <Sidebar onSelectCompany={handleSelectCompany} />
        <Chat />
        <Reports />
      </div>
      {selectedCompany && (
        <CompanyDetails
          company={selectedCompany}
          onClose={() => setSelectedCompany(null)}
        />
      )}
    </div>
  )
}
