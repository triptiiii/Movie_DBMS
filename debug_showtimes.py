import pymysql
from datetime import datetime

def debug_showtimes():
    print("=== SHOWTIMES DEBUG SCRIPT ===")
    
    try:
        # Establish database connection
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = connection.cursor()
        
        # Get all movies
        cursor.execute("SELECT id, title FROM movies")
        movies = cursor.fetchall()
        
        if not movies:
            print("No movies found in database!")
            return
        
        print(f"Found {len(movies)} movies:")
        for movie in movies:
            print(f"\nMovie ID: {movie[0]}, Title: {movie[1]}")
            
            # Check showtimes for this movie
            cursor.execute("""
                SELECT id, movie_id, show_date, show_time, available_seats
                FROM showtimes 
                WHERE movie_id = %s
                ORDER BY show_date, show_time
            """, (movie[0],))
            
            showtimes = cursor.fetchall()
            
            if showtimes:
                print(f"  Found {len(showtimes)} showtimes:")
                for showtime in showtimes:
                    print(f"  - ID: {showtime[0]}, Date: {showtime[2]}, Time: {showtime[3]}, Available seats: {showtime[4]}")
                
                # Check future showtimes specifically
                today = datetime.now().date()
                future_showtimes = 0
                
                for showtime in showtimes:
                    if isinstance(showtime[2], datetime):
                        show_date = showtime[2].date()
                    else:
                        show_date = showtime[2]
                    
                    if show_date >= today:
                        future_showtimes += 1
                
                if future_showtimes > 0:
                    print(f"  ✅ {future_showtimes} future showtimes available")
                else:
                    print(f"  ❌ No future showtimes available - this could be why they're not showing on the website")
            else:
                print("  ❌ No showtimes found for this movie")
            
            print(f"  Checking home route query for movie {movie[0]}...")
            # Simulate the exact query from the home route
            cursor.execute("""
                SELECT id, movie_id, show_date, show_time, total_seats, available_seats 
                FROM showtimes 
                WHERE movie_id = %s AND show_date >= CURDATE() 
                ORDER BY show_date, show_time
            """, (movie[0],))
            home_showtimes = cursor.fetchall()
            
            if home_showtimes:
                print(f"  ✅ Home route would show {len(home_showtimes)} showtimes")
            else:
                print(f"  ❌ Home route would show NO showtimes - problem detected!")
                # Check why no showtimes are returned
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM showtimes 
                    WHERE movie_id = %s
                """, (movie[0],))
                total = cursor.fetchone()[0]
                
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM showtimes 
                    WHERE movie_id = %s AND show_date >= CURDATE()
                """, (movie[0],))
                future = cursor.fetchone()[0]
                
                print(f"    Total showtimes: {total}, Future showtimes: {future}")
                if total > 0 and future == 0:
                    print(f"    All showtimes are in the past. Need to add future showtimes.")
                    
        print("\nChecking date formats in the showtimes table:")
        cursor.execute("SELECT id, show_date, show_time FROM showtimes LIMIT 5")
        sample_dates = cursor.fetchall()
        
        if sample_dates:
            print("Sample date/time formats:")
            for sample in sample_dates:
                print(f"  ID: {sample[0]}")
                print(f"  show_date type: {type(sample[1])}, value: {sample[1]}")
                print(f"  show_time type: {type(sample[2])}, value: {sample[2]}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'connection' in locals() and connection:
            cursor.close()
            connection.close()

if __name__ == "__main__":
    debug_showtimes()
    print("\nTroubleshooting tips:")
    print("1. Make sure the showtimes have future dates (>= CURDATE())")
    print("2. Check if the movie_id in showtimes matches Kesari's movie ID")
    print("3. Restart the Flask server after adding new showtimes") 