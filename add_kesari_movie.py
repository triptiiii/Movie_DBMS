import pymysql
from pymysql import Error
from datetime import datetime
import os

def add_kesari_movie():
    try:
        # Connect to the database
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = conn.cursor()
        
        # Movie details for Kesari Chapter 2
        title = "Kesari Chapter 2"
        description = "The untold story of Havildar Ishar Singh - Back to the battleground. A historical action war film based on the Battle of Saragarhi."
        duration = 150  # in minutes
        release_date = "2024-04-18"  # YYYY-MM-DD format
        
        # Use a predefined image path for Kesari Chapter 2
        # Make sure this image exists in the static/uploads/images directory
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"kesari_chapter2_{timestamp}.jpg"
        
        # Create image directory if it doesn't exist
        upload_dir = 'static/uploads/images'
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save the image (in a real implementation, this would copy from a source)
        # For now, we're just specifying where the image should be stored
        image_path = os.path.join('uploads/images', filename)
        
        # Insert the movie into the database
        query = """
        INSERT INTO movies (title, description, duration, release_date, image_path) 
        VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (title, description, duration, release_date, image_path))
        conn.commit()
        
        print(f"Movie '{title}' added successfully!")
        print(f"Image path set to: {image_path}")
        print("Note: You still need to manually copy the actual image file to this location.")
        
        cursor.close()
        conn.close()
        
    except Error as e:
        print(f"Error adding movie: {e}")
        if 'conn' in locals() and conn:
            conn.rollback()

if __name__ == "__main__":
    add_kesari_movie() 