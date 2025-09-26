import requests
import os
import hashlib
from urllib.parse import urlparse
from datetime import datetime

def safe_filename(url):
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    if not filename or '.' not in filename:
        filename = f"image_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    return filename

def file_hash(filepath):
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def fetch_images(urls):
    os.makedirs("Fetched_Images", exist_ok=True)
    existing_hashes = {file_hash(os.path.join("Fetched_Images", f)): f 
                       for f in os.listdir("Fetched_Images") if os.path.isfile(os.path.join("Fetched_Images", f))}

    for url in urls:
        try:
            response = requests.get(url, timeout=10, headers={"User-Agent": "UbuntuImageFetcher/1.0"})
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print(f"✗ Skipped (not an image): {url}")
                continue

            filename = safe_filename(url)
            filepath = os.path.join("Fetched_Images", filename)

            temp_hash = hashlib.sha256(response.content).hexdigest()
            if temp_hash in existing_hashes:
                print(f"✗ Duplicate skipped: {filename} (already saved as {existing_hashes[temp_hash]})")
                continue

            with open(filepath, "wb") as f:
                f.write(response.content)

            existing_hashes[temp_hash] = filename
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")

        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error: {e}")
        except Exception as e:
            print(f"✗ An error occurred: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    urls = input("Please enter one or more image URLs (separated by spaces): ").split()
    fetch_images(urls)
    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
