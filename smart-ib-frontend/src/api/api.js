const BASE_URL = "http://127.0.0.1:8000"

export async function fetchCompanies() {
  const res = await fetch(`${BASE_URL}/companies`)
  return res.json()
}

export async function sendChat(message) {
  const res = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_input: message })
  })
  return res.json()
}

export async function generateReport(company) {
  const res = await fetch(`${BASE_URL}/company/${company}/report`, {
    method: "POST"
  })
  if (!res.ok) {
    throw new Error('Failed to generate report')
  }
  return res.blob()
}

export async function fetchCompanyData(company) {
  const res = await fetch(`${BASE_URL}/company/${company}`)
  if (res.status === 404) {
    throw new Error("Company data not found")
  }
  return res.json()
}
