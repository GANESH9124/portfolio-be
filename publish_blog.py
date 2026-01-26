import requests
import os
import re
from jose import jwt
from datetime import datetime, timedelta

# --- CONFIGURATION ---
API_URL = "http://localhost:8000"
# Ideally, load this from your be/.env file
SECRET_KEY = "default_secret_should_be_changed" 
ALGORITHM = "HS256"

def create_admin_token():
    """Generates a JWT token with admin role directly using the secret key."""
    expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode = {"sub": "admin_script", "role": "admin", "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def upload_images(token, image_paths):
    """Uploads images to the backend and returns a list of secure URLs."""
    print(f"🚀 Uploading {len(image_paths)} images to Cloudinary...")
    headers = {"Authorization": f"Bearer {token}"}
    files = [("files", open(p, "rb")) for p in image_paths]
    
    response = requests.post(f"{API_URL}/upload", headers=headers, files=files)
    if response.status_code != 200:
        print(f"❌ Upload failed: {response.text}")
        return []
    
    urls = response.json().get("images", [])
    print(f"✅ Uploaded successfully: {urls}")
    return urls

def publish_blog():
    # 1. Generate Token
    token = create_admin_token()
    
    # 2. Setup Paths
    blog_file = "threading.md"
    # Update these with your actual local file paths!
    image_1_path = input("Enter path for Sequential Output image: ").strip()
    image_2_path = input("Enter path for Threaded Output image: ").strip()
    
    if not os.path.exists(image_1_path) or not os.path.exists(image_2_path):
        print("❌ One or more image paths are invalid!")
        return

    # 3. Upload Images
    urls = upload_images(token, [image_1_path, image_2_path])
    if not urls or len(urls) < 2:
        return

    # 4. Read and Transform Content
    with open(blog_file, "r", encoding="utf-8") as f:
        content = f.read()

    # Replace placeholders
    # Note: Regex accounts for the exact formatting used in the polished version
    placeholder_1 = r"> \[!NOTE\]\s*> \*\*Insert Screenshot of Sequential Output Here\*\*"
    placeholder_2 = r"> \[!NOTE\]\s*> \*\*Insert Screenshot of Threaded Output Here\*\*"
    
    content = re.sub(placeholder_1, f"![Sequential Output]({urls[0]})", content)
    content = re.sub(placeholder_2, f"![Threaded Output]({urls[1]})", content)

    # 5. Extract Metadata
    # Title is the first line (removing # and stripping)
    title = content.split('\n')[0].replace('#', '').strip()
    # Description: Use the first 150 chars of the third line (first paragraph)
    lines = [line for line in content.split('\n') if line.strip()]
    description = lines[2][:150] + "..." if len(lines) > 2 else "A blog about threading."

    # 6. Submit Blog
    payload = {
        "title": title,
        "description": description,
        "content": content,
        "tags": "Python, Threading, Concurrency",
        "images": urls
    }

    print(f"📤 Publishing blog: '{title}'...")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(f"{API_URL}/blogs", headers=headers, json=payload)
    
    if response.status_code == 201:
        print("🎉 Blog published successfully!")
        print(f"View it at: http://localhost:3000/blog/{response.json().get('id')}")
    else:
        print(f"❌ Failed to publish: {response.text}")

if __name__ == "__main__":
    publish_blog()
