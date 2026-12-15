import os
import requests
from msal import ConfidentialClientApplication
from dotenv import load_dotenv

load_dotenv()

TENANT_ID     = os.getenv("TENANT_ID")
CLIENT_ID     = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
SITE_ID       = os.getenv("SHAREPOINT_SITE_ID")
DRIVE_ID      = os.getenv("DRIVE_ID")
FOLDER_PATH   = os.getenv("FOLDER_PATH")

AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPES    = ["https://graph.microsoft.com/.default"]

def get_access_token() -> str:
    """Obtiene token de autenticación con Azure AD."""
    app = ConfidentialClientApplication(
        CLIENT_ID,
        authority=AUTHORITY,
        client_credential=CLIENT_SECRET
    )
    result = app.acquire_token_silent(SCOPES, account=None)
    if not result:
        result = app.acquire_token_for_client(scopes=SCOPES)
    if "access_token" in result:
        return result["access_token"]
    raise Exception(f"❌ Error autenticando: {result.get('error_description')}")

def list_pdf_files() -> list[dict]:
    """Lista todos los PDFs de la carpeta en SharePoint."""
    token   = get_access_token()
    headers = {"Authorization": f"Bearer {token}"}
    url = (
        f"https://graph.microsoft.com/v1.0/drives/{DRIVE_ID}"
        f"/root:{FOLDER_PATH}:/children"
    )
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    files = []
    for item in response.json().get("value", []):
        if item["name"].lower().endswith(".pdf"):
            files.append({
                "name":         item["name"],
                "download_url": item.get("@microsoft.graph.downloadUrl", ""),
                "web_url":      item.get("webUrl", "")
            })
    return files

def download_pdf_bytes(download_url: str) -> bytes:
    """Descarga el contenido de un PDF desde SharePoint."""
    response = requests.get(download_url)
    response.raise_for_status()
    return response.content