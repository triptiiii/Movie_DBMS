import pymysql
from pymysql import Error

def update_movies_table():
    try:
        # Connect to the database
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = conn.cursor()
        
        # Check if image_path column exists in movies table
        cursor.execute("SHOW COLUMNS FROM movies LIKE 'image_path'")
        column_exists = cursor.fetchone()
        
        if not column_exists:
            print("Adding image_path column to movies table...")
            cursor.execute("ALTER TABLE movies ADD COLUMN image_path VARCHAR(255)")
            conn.commit()
            print("Column added successfully!")
        else:
            print("image_path column already exists in movies table.")
        
        cursor.close()
        conn.close()
        
    except Error as e:
        print(f"Error updating movies table: {e}")
        if conn:
            conn.rollback()

if __name__ == "__main__":
    update_movies_table() 