import pymysql
from datetime import datetime

def debug_ticket_route():
    print("=== DEBUGGING VIEW TICKET ROUTE ===")
    
    try:
        # Establish database connection
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        
        cursor = connection.cursor(pymysql.cursors.DictCursor)
        
        # Get all bookings to test with
        cursor.execute("""
            SELECT b.id
            FROM bookings b
            LIMIT 5
        """)
        bookings = cursor.fetchall()
        
        if not bookings:
            print("❌ No bookings found in database!")
            return
        
        print(f"Found {len(bookings)} bookings for testing:")
        for booking in bookings:
            print(f"  Booking ID: {booking['id']}")
        
        # Test the first booking
        test_booking_id = bookings[0]['id']
        print(f"\nTesting view_ticket route with booking_id: {test_booking_id}")
        
        # Simulate the view_ticket SQL query
        try:
            cursor.execute("""
                SELECT b.id, m.title as movie_title, 
                       s.show_date, s.show_time, 
                       b.customer_name, b.email, b.number_of_tickets, 
                       b.booking_date
                FROM bookings b
                JOIN showtimes s ON b.showtime_id = s.id
                JOIN movies m ON s.movie_id = m.id
                WHERE b.id = %s
            """, (test_booking_id,))
            booking_raw = cursor.fetchone()
            
            if not booking_raw:
                print(f"❌ Booking with ID {test_booking_id} not found in database!")
                return
            
            print("✅ Successfully retrieved booking details:")
            for key, value in booking_raw.items():
                print(f"  {key}: {value} (type: {type(value)})")
            
            # Test date formatting
            print("\nTesting date formatting:")
            try:
                if isinstance(booking_raw['show_date'], str):
                    formatted_date = booking_raw['show_date']
                    print(f"  show_date is already a string: {formatted_date}")
                else:
                    formatted_date = booking_raw['show_date'].strftime('%Y/%m/%d')
                    print(f"  formatted show_date: {formatted_date}")
                
                if isinstance(booking_raw['show_time'], str):
                    formatted_time = booking_raw['show_time']
                    print(f"  show_time is already a string: {formatted_time}")
                else:
                    formatted_time = booking_raw['show_time'].strftime('%H:%M')
                    print(f"  formatted show_time: {formatted_time}")
                
                if isinstance(booking_raw['booking_date'], str):
                    booking_date = booking_raw['booking_date']
                    print(f"  booking_date is already a string: {booking_date}")
                else:
                    booking_date = booking_raw['booking_date'].strftime('%Y/%m/%d %H:%M')
                    print(f"  formatted booking_date: {booking_date}")
                
                booking = {
                    'id': booking_raw['id'],
                    'movie_title': booking_raw['movie_title'],
                    'formatted_date': formatted_date,
                    'formatted_time': formatted_time,
                    'customer_name': booking_raw['customer_name'],
                    'email': booking_raw['email'],
                    'number_of_tickets': booking_raw['number_of_tickets'],
                    'booking_date': booking_date
                }
                
                print("\n✅ Final booking object for template:")
                for key, value in booking.items():
                    print(f"  {key}: {value}")
                
                print("\n🔍 The following information would be used in the ticket template:")
                print(f"  Booking #{booking['id']}")
                print(f"  Movie: {booking['movie_title']}")
                print(f"  Date: {booking['formatted_date']}")
                print(f"  Time: {booking['formatted_time']}")
                print(f"  Customer: {booking['customer_name']} ({booking['email']})")
                print(f"  Tickets: {booking['number_of_tickets']}")
                print(f"  Booked on: {booking['booking_date']}")
                
            except Exception as e:
                print(f"❌ Error formatting dates: {e}")
        
        except Exception as e:
            print(f"❌ Error executing query: {e}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'connection' in locals() and connection:
            cursor.close()
            connection.close()

if __name__ == "__main__":
    debug_ticket_route()
    
    print("\n=== COMMON ISSUES AND FIXES ===")
    print("1. Check that the URL is correctly generated in the template")
    print("   - Template should use: url_for('view_ticket', booking_id=booking.id)")
    print("2. Check that the route and function definitions match")
    print("   - Route should be @app.route('/ticket/<int:booking_id>', endpoint='view_ticket')")
    print("   - Function should be def view_ticket(booking_id):")
    print("3. Check for missing 'ticket_confirmation.html' template")
    print("4. Check that all required templates exist and are correctly formatted")
    print("5. Ensure database connection parameters are correct") 