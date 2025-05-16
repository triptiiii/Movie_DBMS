import os
import shutil
import sys
from datetime import datetime

def save_uploaded_image(source_image_path):
    # Create the upload directory if it doesn't exist
    upload_dir = 'static/uploads/images'
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate a unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"kesari_chapter2_{timestamp}.jpg"
    
    # Get the destination path
    dest_path = os.path.join(upload_dir, filename)
    
    try:
        # Copy the image file to our uploads directory
        shutil.copy2(source_image_path, dest_path)
        print(f"Image saved successfully to: {dest_path}")
        # Return the relative path for storing in the database
        return os.path.join('uploads/images', filename)
    except Exception as e:
        print(f"Error saving image: {e}")
        return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python save_image.py <path_to_image>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    saved_path = save_uploaded_image(image_path)
    if saved_path:
        print(f"Image saved successfully. Database path: {saved_path}")
    else:
        print("Failed to save image.") 