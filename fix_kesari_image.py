import os
import shutil
import sys

def fix_kesari_image():
    """
    This script helps place the Kesari Chapter 2 image in the correct location.
    Usage: python fix_kesari_image.py <path_to_your_downloaded_image>
    """
    if len(sys.argv) < 2:
        print("ERROR: You need to provide the path to your downloaded Kesari poster image")
        print("Usage: python fix_kesari_image.py <path_to_your_downloaded_image>")
        print("Example: python fix_kesari_image.py C:\\Downloads\\kesari_poster.jpg")
        return False
    
    source_image = sys.argv[1]
    if not os.path.exists(source_image):
        print(f"ERROR: The provided image path does not exist: {source_image}")
        return False
    
    # Destination path
    dest_path = "static/uploads/images/kesari_chapter2_20250515231430.jpg"
    
    try:
        # Copy the image file, overwriting the placeholder
        shutil.copy2(source_image, dest_path)
        print(f"✅ Image successfully copied to: {dest_path}")
        print(f"✅ Image size: {os.path.getsize(dest_path)} bytes")
        return True
    except Exception as e:
        print(f"❌ Error copying image: {e}")
        return False

if __name__ == "__main__":
    print("=== KESARI CHAPTER 2 IMAGE FIXER ===")
    if len(sys.argv) < 2:
        print("\nINSTRUCTIONS:")
        print("1. Download/save the Kesari Chapter 2 poster image to your computer")
        print("2. Run this script with the path to your downloaded image:")
        print("   python fix_kesari_image.py <path_to_your_downloaded_image>")
        print("\nExample:")
        print("   python fix_kesari_image.py C:\\Downloads\\kesari_poster.jpg")
    else:
        if fix_kesari_image():
            print("\n✅ Image fixed successfully! The poster should now display correctly.")
            print("   Refresh your browser to see the changes.")
        else:
            print("\n❌ Failed to fix the image. Please check the errors above.") 