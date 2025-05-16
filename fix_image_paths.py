import pymysql
import os

def fix_image_paths():
    try:
        # Connect to the database
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, image_path FROM movies WHERE image_path IS NOT NULL")
        movies = cursor.fetchall()
        
        print("=== FIXING IMAGE PATHS ===")
        
        for movie in movies:
            movie_id, title, image_path = movie
            print(f"\nMovie: {title} (ID: {movie_id})")
            print(f"Current path: {image_path}")
            
            if image_path and '\\' in image_path:
                # Replace all backslashes with forward slashes
                fixed_path = image_path.replace('\\', '/')
                
                # Update the database
                cursor.execute("UPDATE movies SET image_path = %s WHERE id = %s", 
                              (fixed_path, movie_id))
                print(f"✅ Updated path to: {fixed_path}")
            else:
                print("✓ Path looks good (no backslashes)")
        
        # Commit all changes
        conn.commit()
        print("\n✅ All paths fixed! Please restart Flask to see the changes.")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals() and conn:
            conn.rollback()

if __name__ == "__main__":
    fix_image_paths() 