import pymysql
from datetime import datetime

def check_showtimes_template():
    print("=== CHECKING MOVIE_SHOWTIMES DICTIONARY FOR TEMPLATE ===")
    
    try:
        # Establish database connection
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = connection.cursor()
        
        # Get all movies - similar to home route
        cursor.execute("SELECT * FROM movies")
        movies_raw = cursor.fetchall()
        
        # Normalize image paths - just like in home route
        movies = []
        for movie in movies_raw:
            if len(movie) > 5 and movie[5]:
                # Create a modified tuple with normalized path
                movie_list = list(movie)
                movie_list[5] = movie[5].replace('\\', '/')
                movies.append(tuple(movie_list))
            else:
                movies.append(movie)
        
        print(f"Found {len(movies)} movies")
        for movie in movies:
            print(f"\nMovie ID: {movie[0]}, Title: {movie[1]}")
        
        # Get showtimes for each movie - like in home route
        movie_showtimes = {}
        for movie in movies:
            try:
                cursor.execute("""
                    SELECT id, movie_id, show_date, show_time, total_seats, available_seats 
                    FROM showtimes 
                    WHERE movie_id = %s AND show_date >= CURDATE() 
                    ORDER BY show_date, show_time
                """, (movie[0],))
                showtimes = cursor.fetchall()
                if showtimes:
                    movie_showtimes[movie[0]] = showtimes
                    print(f"✅ Found {len(showtimes)} showtimes for movie {movie[1]} (ID: {movie[0]})")
                else:
                    print(f"❌ No showtimes found for movie {movie[1]} (ID: {movie[0]})")
            except Exception as e:
                print(f"Error fetching showtimes for movie {movie[0]}: {e}")
                continue
        
        # Check the movie_showtimes dictionary structure
        print("\nDictionary keys in movie_showtimes:")
        for key in movie_showtimes.keys():
            print(f"  Key: {key} (type: {type(key)})")
        
        # Now check the template condition
        print("\nChecking template condition for each movie:")
        for movie in movies:
            movie_id = movie[0]
            title = movie[1]
            
            # Print the exact same condition used in the template
            condition_result = (movie_id in movie_showtimes and 
                                len(movie_showtimes.get(movie_id, [])) > 0)
            
            print(f"Movie: {title} (ID: {movie_id})")
            print(f"  movie_id in movie_showtimes: {movie_id in movie_showtimes}")
            print(f"  movie_showtimes.get({movie_id}, []) has length: {len(movie_showtimes.get(movie_id, []))}")
            print(f"  Template condition would evaluate to: {condition_result}")
        
        # Check how this would look in the template rendering 
        print("\nThis is how it would render in the template:")
        for movie in movies:
            movie_id = movie[0]
            title = movie[1]
            
            if movie_id in movie_showtimes and len(movie_showtimes.get(movie_id, [])) > 0:
                print(f"✅ Movie {title} (ID: {movie_id}) would show showtimes:")
                for showtime in movie_showtimes[movie_id]:
                    print(f"  - Date: {showtime[2]}, Time: {showtime[3]}, Seats: {showtime[5]}")
            else:
                print(f"❌ Movie {title} (ID: {movie_id}) would NOT show any showtimes")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'connection' in locals() and connection:
            cursor.close()
            connection.close()

if __name__ == "__main__":
    check_showtimes_template() 