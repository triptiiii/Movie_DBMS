import pymysql
from datetime import datetime, timedelta

def fix_kesari_showtimes():
    try:
        # Establish database connection
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = connection.cursor()
        
        # Find Kesari Chapter 2 movie ID
        cursor.execute("SELECT id, title FROM movies WHERE title LIKE '%Kesari%'")
        movie = cursor.fetchone()
        
        if not movie:
            print("❌ Kesari movie not found in database!")
            return False
        
        movie_id = movie[0]
        movie_title = movie[1]
        print(f"✅ Found movie: {movie_title} with ID: {movie_id}")
        
        # Check existing showtimes
        cursor.execute("SELECT id, show_date, show_time FROM showtimes WHERE movie_id = %s", (movie_id,))
        existing_showtimes = cursor.fetchall()
        
        if existing_showtimes:
            print(f"Found {len(existing_showtimes)} existing showtimes:")
            for showtime in existing_showtimes:
                print(f"  - ID: {showtime[0]}, Date: {showtime[1]}, Time: {showtime[2]}")
        else:
            print("No showtimes found for this movie.")
        
        # Add new showtimes if none exist
        if not existing_showtimes:
            # Add showtimes for next 7 days
            today = datetime.now().date()
            showtimes_added = 0
            
            for i in range(7):  # Next 7 days
                show_date = today + timedelta(days=i)
                
                # Add three showtimes per day
                times = ["10:00", "14:30", "19:00"]
                for show_time in times:
                    try:
                        cursor.execute("""
                            INSERT INTO showtimes 
                            (movie_id, show_date, show_time, total_seats, available_seats) 
                            VALUES (%s, %s, %s, %s, %s)
                        """, (movie_id, show_date, show_time, 100, 100))
                        showtimes_added += 1
                    except Exception as e:
                        print(f"Error adding showtime: {e}")
            
            connection.commit()
            print(f"✅ Added {showtimes_added} new showtimes for {movie_title}")
        else:
            # Check if existing showtimes are in the future
            future_showtimes = 0
            today = datetime.now().date()
            
            for showtime in existing_showtimes:
                if isinstance(showtime[1], datetime):
                    show_date = showtime[1].date()
                else:
                    show_date = showtime[1]
                
                if show_date >= today:
                    future_showtimes += 1
            
            if future_showtimes == 0:
                print("All existing showtimes are in the past. Adding new showtimes...")
                
                # Add new showtimes for next 7 days
                showtimes_added = 0
                for i in range(7):  # Next 7 days
                    show_date = today + timedelta(days=i)
                    
                    # Add three showtimes per day
                    times = ["10:00", "14:30", "19:00"]
                    for show_time in times:
                        try:
                            cursor.execute("""
                                INSERT INTO showtimes 
                                (movie_id, show_date, show_time, total_seats, available_seats) 
                                VALUES (%s, %s, %s, %s, %s)
                            """, (movie_id, show_date, show_time, 100, 100))
                            showtimes_added += 1
                        except Exception as e:
                            print(f"Error adding showtime: {e}")
                
                connection.commit()
                print(f"✅ Added {showtimes_added} new showtimes for {movie_title}")
            else:
                print(f"✅ Found {future_showtimes} future showtimes. No need to add more.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if 'connection' in locals() and connection:
            cursor.close()
            connection.close()

if __name__ == "__main__":
    print("=== KESARI CHAPTER 2 SHOWTIMES FIXER ===")
    
    if fix_kesari_showtimes():
        print("\n✅ DONE! Please restart your Flask server and check if showtimes are displayed now.")
        print("   If the showtimes still don't appear, check if:")
        print("   1. The date format in database matches what the app expects")
        print("   2. The movie_id in showtimes table matches Kesari's movie_id")
    else:
        print("\n❌ Failed to fix showtimes. Please check the errors above.") 