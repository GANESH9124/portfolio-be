import requests
import os
from jose import jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load secret key from .env to generate token
load_dotenv()

# --- CONFIGURATION ---
API_URL = "http://localhost:8000"
SECRET_KEY = os.getenv("ADMIN_SECRET", "default_secret_should_be_changed") 
ALGORITHM = "HS256"

def create_admin_token():
    """Generates a short-lived JWT token to authenticate the upload."""
    expire = datetime.utcnow() + timedelta(minutes=5)
    to_encode = {"sub": "upload_script", "role": "admin", "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def upload_image():
    image_path = input("📂 Enter the full path of the image you want to upload: ").strip()
    
    # Remove quotes if the user copied path with them
    image_path = image_path.replace('"', '').replace("'", "")

    if not os.path.exists(image_path):
        print(f"❌ Error: The path '{image_path}' does not exist.")
        return

    token = create_admin_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        with open(image_path, "rb") as f:
            files = [("files", (os.path.basename(image_path), f, "image/jpeg"))]
            print(f"🚀 Uploading '{os.path.basename(image_path)}' to Cloudinary...")
            
            response = requests.post(f"{API_URL}/upload", headers=headers, files=files)
            
            if response.status_code == 200:
                url = response.json().get("images", [])[0]
                print("\n✅ Upload Successful!")
                print("-" * 30)
                print(f"🔗 Cloudinary URL:\n{url}")
                print("-" * 30)
                print("\n💡 You can now paste this into your Markdown as:")
                print(f"![Description]({url})")
            else:
                print(f"❌ Upload failed ({response.status_code}): {response.text}")
                
    except Exception as e:
        print(f"❌ An error occurred: {str(e)}")

if __name__ == "__main__":
    upload_image()
