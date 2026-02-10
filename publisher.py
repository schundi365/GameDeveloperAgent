import requests
import os
import zipfile
import io
import hashlib

class GamePublisher:
    def __init__(self):
        self.access_token = os.getenv("NETLIFY_AUTH_TOKEN")
        self.api_url = "https://api.netlify.com/api/v1/sites"
    
    def publish_to_netlify(self, html_content, site_name_prefix="game-agent"):
        """
        Publishes the given HTML content to a new Netlify site.
        """
        if not self.access_token:
            raise ValueError("Netlify Auth Token not found. Please set NETLIFY_AUTH_TOKEN in .env")

        # Create a specific folder structure for upload if needed, 
        # but for single file, we can zip it.
        
        # Create a ZIP file in memory
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
            zip_file.writestr("index.html", html_content)
        
        zip_data = zip_buffer.getvalue()
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/zip"
        }
        
        # Generate a unique hash for the site name to avoid collisions if we wanted specific names
        # But letting Netlify auto-generate random names is often safer for "demos"
        # To make it "autonomous", we just POST to /sites
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                data=zip_data
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                return {
                    "success": True,
                    "url": data.get("ssl_url"),
                    "admin_url": data.get("admin_url"),
                    "site_id": data.get("id"),
                    "site_name": data.get("name")
                }
            else:
                return {
                    "success": False,
                    "error": f"Failed to upload: {response.text}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
