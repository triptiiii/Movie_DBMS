import pymysql
from pymysql import Error

def delete_all_movies():
    try:
        # Connect to the database
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = conn.cursor()
        
        print("Deleting all bookings...")
        cursor.execute("DELETE FROM bookings")
        print(f"Deleted {cursor.rowcount} bookings.")
        
        print("Deleting all showtimes...")
        cursor.execute("DELETE FROM showtimes")
        print(f"Deleted {cursor.rowcount} showtimes.")
        
        print("Deleting all movies...")
        cursor.execute("DELETE FROM movies")
        print(f"Deleted {cursor.rowcount} movies.")
        
        # Commit the changes
        conn.commit()
        print("All movie data has been deleted successfully!")
        
        cursor.close()
        conn.close()
        
    except Error as e:
        print(f"Error deleting movies: {e}")
        if conn:
            conn.rollback()

if __name__ == "__main__":
    confirmation = input("This will delete ALL movies and related data. Are you sure? (yes/no): ")
    if confirmation.lower() == "yes":
        delete_all_movies()
    else:
        print("Operation cancelled.") 