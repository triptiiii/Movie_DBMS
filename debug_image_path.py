import pymysql
import os

def debug_image_paths():
    try:
        # Connect to the database
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, image_path FROM movies")
        movies = cursor.fetchall()
        
        print("=== IMAGE PATH DEBUGGING ===")
        print(f"Found {len(movies)} movies in database")
        
        for movie in movies:
            movie_id, title, image_path = movie
            print(f"\nMovie ID: {movie_id}")
            print(f"Title: {title}")
            print(f"Stored Image Path: {image_path}")
            
            if image_path:
                # Check if the file exists in the static directory
                static_path = os.path.join('static', image_path)
                abs_path = os.path.abspath(static_path)
                
                print(f"Full Static Path: {static_path}")
                print(f"Absolute Path: {abs_path}")
                
                if os.path.exists(static_path):
                    file_size = os.path.getsize(static_path)
                    print(f"✅ File exists: {file_size} bytes")
                    # Check if it's a valid image file (not just text)
                    with open(static_path, 'rb') as f:
                        header = f.read(10)
                        if header.startswith(b'\xff\xd8'):  # JPEG signature
                            print("✅ File is a valid JPEG image")
                        else:
                            print("❌ File exists but is NOT a valid JPEG image")
                            print(f"File starts with: {header}")
                else:
                    print(f"❌ File does NOT exist at path: {static_path}")
            else:
                print("❌ No image path stored for this movie")
        
        cursor.close()
        conn.close()
        
        # Also check if the directory exists
        uploads_dir = 'static/uploads/images'
        if os.path.exists(uploads_dir):
            print(f"\n✅ Upload directory exists: {uploads_dir}")
            print("Files in upload directory:")
            for file in os.listdir(uploads_dir):
                print(f"  - {file}")
        else:
            print(f"\n❌ Upload directory does NOT exist: {uploads_dir}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_image_paths() 