import os

def check_image():
    # Full path to where the image should be
    image_path = "static/uploads/images/kesari_chapter2_20250515231430.jpg"
    
    # Check if the file exists
    if os.path.exists(image_path):
        print(f"✅ Image found at: {image_path}")
        print(f"✅ Image size: {os.path.getsize(image_path)} bytes")
        return True
    else:
        print(f"❌ Image NOT found at: {image_path}")
        print(f"Current working directory: {os.getcwd()}")
        
        # Check if the directory exists
        dir_path = os.path.dirname(image_path)
        if os.path.exists(dir_path):
            print(f"✅ Directory exists: {dir_path}")
            print("Files in this directory:")
            for file in os.listdir(dir_path):
                print(f"  - {file}")
        else:
            print(f"❌ Directory does NOT exist: {dir_path}")
        
        return False

if __name__ == "__main__":
    if check_image():
        print("Your image is in the correct location and should display correctly.")
    else:
        print("==== INSTRUCTIONS TO FIX ====")
        print("1. Save the Kesari Chapter 2 poster image from our conversation")
        print("2. Rename it to exactly: kesari_chapter2_20250515231430.jpg")
        print("3. Place it in: static/uploads/images/ folder")
        print("4. Restart the Flask application") 