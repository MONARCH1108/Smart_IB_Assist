import json
from pathlib import Path
from typing import Dict, Optional

def load_company_json(
        companies_dir: str | Path,
        company_name: str,
) -> Optional[dict]:
    
    companies_dir = Path(companies_dir)
    if not companies_dir.exists() or not companies_dir.is_dir():
        raise ValueError(f"Invalid companies directory: {companies_dir}")
    
    file_name = company_name.lower().replace(" ", "_") + ".json"
    file_path = companies_dir / file_name
    if not file_path.exists():
        return None

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)
    
if __name__ == "__main__":
    data = load_company_json(
        companies_dir=r"C:\Users\abhay\OneDrive\Desktop\Smart-IB-Assist\Smart_IB_Assist\single_company_agent\memory\storage\companies",
        company_name="google"
    )

    print("Loaded:", data is not None)
    if data:
        print("Keys:", data.keys())
