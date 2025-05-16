import pymysql
import os
import shutil

def fix_kesari_image_path():
    try:
        # Connect to the database
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = conn.cursor()
        
        # Find the Kesari Chapter 2 movie
        cursor.execute("SELECT id, title, image_path FROM movies WHERE title LIKE '%Kesari%'")
        movie = cursor.fetchone()
        
        if not movie:
            print("❌ Kesari Chapter 2 movie not found in database!")
            return
        
        movie_id, title, current_image_path = movie
        print(f"Found movie: {title} (ID: {movie_id})")
        print(f"Current image path: {current_image_path}")
        
        # Find the working emergency image
        cursor.execute("SELECT id, title, image_path FROM movies WHERE image_path IS NOT NULL AND title='Emergency'")
        emergency_movie = cursor.fetchone()
        
        if emergency_movie:
            _, _, emergency_image_path = emergency_movie
            print(f"Found working image path from Emergency movie: {emergency_image_path}")
            
            # Update the Kesari movie with the working image path
            cursor.execute("UPDATE movies SET image_path = %s WHERE id = %s", 
                          (emergency_image_path, movie_id))
            conn.commit()
            print(f"✅ Updated Kesari Chapter 2 image path to: {emergency_image_path}")
        else:
            # Create a new image path
            working_image_path = "uploads/images/Kesari_Chapter_2_20250515232207.jpg"
            cursor.execute("UPDATE movies SET image_path = %s WHERE id = %s", 
                          (working_image_path, movie_id))
            conn.commit()
            print(f"✅ Updated Kesari Chapter 2 image path to: {working_image_path}")
            
        cursor.close()
        conn.close()
        
        print("✅ Image path fixed! Please restart Flask to see the changes.")
        
    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals() and conn:
            conn.rollback()

if __name__ == "__main__":
    fix_kesari_image_path() 