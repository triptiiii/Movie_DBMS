import pymysql
from pymysql import Error

def add_kesari_movie_with_image():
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
        
        # Use the image path created by save_kesari_image.py
        # Replace this with the path from the script output
        image_path = "uploads/images/kesari_chapter2_20250515231430.jpg"
        
        # Insert the movie into the database
        query = """
        INSERT INTO movies (title, description, duration, release_date, image_path) 
        VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (title, description, duration, release_date, image_path))
        conn.commit()
        
        # Get the ID of the newly added movie
        movie_id = cursor.lastrowid
        
        print(f"Movie '{title}' added successfully with ID: {movie_id}!")
        print(f"Image path: {image_path}")
        print("You should now download the Kesari Chapter 2 poster and place it at:")
        print(f"static/{image_path}")
        
        cursor.close()
        conn.close()
        
    except Error as e:
        print(f"Error adding movie: {e}")
        if 'conn' in locals() and conn:
            conn.rollback()

if __name__ == "__main__":
    add_kesari_movie_with_image() 