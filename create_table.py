import pymysql
from pymysql import Error

def create_tables():
    try:
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = conn.cursor()
        
        # Check if movies table exists
        cursor.execute("SHOW TABLES LIKE 'movies'")
        movies_exists = cursor.fetchone()
        
        if not movies_exists:
            print("Creating movies table...")
            
            # Create movies table
            create_movies_query = """
            CREATE TABLE movies (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(100) NOT NULL,
                description TEXT NOT NULL,
                duration INT NOT NULL,
                release_date DATE NOT NULL
            )
            """
            cursor.execute(create_movies_query)
            print("Movies table created successfully!")
        else:
            print("Movies table already exists.")
        
        # Check if showtimes table exists
        cursor.execute("SHOW TABLES LIKE 'showtimes'")
        showtimes_exists = cursor.fetchone()
        
        if not showtimes_exists:
            print("Creating showtimes table...")
            
            # Create showtimes table
            create_showtimes_query = """
            CREATE TABLE showtimes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                movie_id INT NOT NULL,
                show_date DATE NOT NULL,
                show_time TIME NOT NULL,
                total_seats INT NOT NULL DEFAULT 100,
                available_seats INT NOT NULL DEFAULT 100,
                FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE
            )
            """
            cursor.execute(create_showtimes_query)
            print("Showtimes table created successfully!")
        else:
            print("Showtimes table already exists.")
        
        # Check if bookings table exists
        cursor.execute("SHOW TABLES LIKE 'bookings'")
        bookings_exists = cursor.fetchone()
        
        if not bookings_exists:
            print("Creating bookings table...")
            
            # Create bookings table
            create_bookings_query = """
            CREATE TABLE bookings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                showtime_id INT NOT NULL,
                customer_name VARCHAR(100) NOT NULL,
                email VARCHAR(100) NOT NULL,
                number_of_tickets INT NOT NULL,
                booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (showtime_id) REFERENCES showtimes(id) ON DELETE CASCADE
            )
            """
            cursor.execute(create_bookings_query)
            print("Bookings table created successfully!")
        else:
            print("Bookings table already exists.")
            
        cursor.close()
        conn.close()
        
    except Error as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_tables() 