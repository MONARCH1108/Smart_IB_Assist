import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional

def resolve_wikipedia_page(company_query: str) -> Optional[str]:
    """
    Resolves a fuzzy company name to the most likely Wikipedia page URL
    using the official Wikipedia Search API.
    """
    api_url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": company_query,
        "format": "json",
        "srlimit": 5
    }
    headers = {
        "User-Agent": "Smart-IB-Assist/1.0 (contact: dev@smart-ib-assist.ai)"
    }
    try:
        response = requests.get(
            api_url,
            params=params,
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
    except requests.RequestException as e:
        print("Request failed:", e)
        return None
    data = response.json()
    search_results = data.get("query", {}).get("search", [])
    if not search_results:
        return None
    page_title = search_results[0]["title"]
    return f"https://en.wikipedia.org/wiki/{page_title.replace(' ', '_')}"

def get_company_profile_from_wikipedia(company_query: str) -> Dict:
    """
    Resolves a company name to Wikipedia and extracts basic company information.
    No guessing. No hallucination. Wikipedia-only facts.
    """

    wikipedia_url = resolve_wikipedia_page(company_query)

    if not wikipedia_url:
        return {
            "company_name": company_query,
            "error": "Wikipedia page not found",
            "source": "wikipedia"
        }

    headers = {
        "User-Agent": "Smart-IB-Assist/1.0 (contact: dev@smart-ib-assist.ai)"
    }

    try:
        response = requests.get(wikipedia_url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        return {
            "company_name": company_query,
            "wikipedia_url": wikipedia_url,
            "error": str(e),
            "source": "wikipedia"
        }

    soup = BeautifulSoup(response.text, "html.parser")

    # ---------------------------
    # Mandatory fields
    # ---------------------------
    title_tag = soup.find("h1", id="firstHeading")
    wikipedia_title = title_tag.text.strip() if title_tag else None

    summary = None
    for p in soup.select("p"):
        text = p.get_text(strip=True)
        if text:
            summary = text
            break

    # ---------------------------
    # Infobox extraction
    # ---------------------------
    infobox = soup.find("table", class_="infobox")
    infobox_data = {}

    if infobox:
        for row in infobox.find_all("tr"):
            header = row.find("th")
            value = row.find("td")
            if header and value:
                key = header.get_text(" ", strip=True).lower()
                val = value.get_text(" ", strip=True)
                infobox_data[key] = val

    # ---------------------------
    # Strongly useful fields
    # ---------------------------
    founded = infobox_data.get("founded")
    headquarters = infobox_data.get("headquarters")
    industry = infobox_data.get("industry")
    products = infobox_data.get("products")
    key_people = infobox_data.get("key people") or infobox_data.get("founders")

    # ---------------------------
    # Optional fields (best-effort)
    # ---------------------------
    revenue = infobox_data.get("revenue")
    employees = infobox_data.get("number of employees")

    public_private = None
    if "traded as" in infobox_data or "stock symbol" in infobox_data:
        public_private = "public"
    elif "type" in infobox_data:
        public_private = infobox_data.get("type")

    return {
        # Mandatory
        "company_name": company_query,
        "wikipedia_title": wikipedia_title,
        "wikipedia_url": wikipedia_url,
        "summary": summary,

        # Strongly useful
        "founded": founded,
        "headquarters": headquarters,
        "industry": industry,
        "products_services": products,
        "key_people": key_people,

        # Optional
        "revenue": revenue,
        "number_of_employees": employees,
        "public_private_hint": public_private,

        # Metadata
        "source": "wikipedia"
    }

if __name__ == "__main__":
    company = input("Enter company name: ").strip()
    profile = get_company_profile_from_wikipedia(company)

    print("\n--- Company Profile (Wikipedia) ---")
    for k, v in profile.items():
        print(f"{k}: {v}")