from flask import Flask, render_template, flash, request, redirect, url_for
import pymysql
from pymysql import Error
from datetime import datetime
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "movie_booking_secret_key"

# Configure upload settings
UPLOAD_FOLDER = 'static/uploads/images'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    try:
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="manifestation777",
            database="movie_booking"
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL database: {e}")
        return None

# Add a helper function to normalize file paths
def normalize_path(path):
    if path:
        return path.replace('\\', '/')
    return path

@app.route('/')
def home():
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return render_template('movies.html', movies=[])
    
    try:
        cursor = conn.cursor()
        # Get all movies
        cursor.execute("SELECT * FROM movies")
        movies_raw = cursor.fetchall()
        
        # Normalize image paths
        movies = []
        for movie in movies_raw:
            if len(movie) > 5 and movie[5]:  # If there's an image path
                # Create a modified tuple with normalized path
                movie_list = list(movie)
                movie_list[5] = normalize_path(movie[5])
                movies.append(tuple(movie_list))
            else:
                movies.append(movie)
        
        # Get showtimes for each movie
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
            except Error as e:
                print(f"Error fetching showtimes for movie {movie[0]}: {e}")
                continue
        
        cursor.close()
        conn.close()
        return render_template('movies.html', movies=movies, movie_showtimes=movie_showtimes)
    except Error as e:
        flash(f"Error retrieving movies: {e}", "error")
        if conn:
            conn.close()
        return render_template('movies.html', movies=[])

@app.route('/add', methods=['GET', 'POST'])
def add_movie():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        duration = request.form.get('duration')
        release_date = request.form.get('release_date')
        
        if not title or not description or not duration or not release_date:
            flash('All fields are required', 'error')
            return render_template('add_movie.html')
        
        # Handle image upload
        image_path = None
        if 'movie_image' in request.files:
            file = request.files['movie_image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add timestamp to filename to avoid duplicates
                file_parts = os.path.splitext(filename)
                timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
                new_filename = f"{file_parts[0]}_{timestamp}{file_parts[1]}"
                
                # Create upload folder if it doesn't exist
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], new_filename)
                file.save(file_path)
                image_path = os.path.join('uploads/images', new_filename)
            
        conn = get_db_connection()
        if conn is None:
            flash("Database connection failed!", "error")
            return render_template('add_movie.html')
        
        try:
            cursor = conn.cursor()
            query = """
            INSERT INTO movies (title, description, duration, release_date, image_path) 
            VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (title, description, duration, release_date, image_path))
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Movie added successfully!', 'success')
            return redirect(url_for('home'))
        except Error as e:
            conn.rollback()
            flash(f"Error adding movie: {e}", "error")
            if conn:
                conn.close()
            return render_template('add_movie.html')
    
    return render_template('add_movie.html')

@app.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return redirect(url_for('home'))
    
    try:
        cursor = conn.cursor()
        
        # Get movie details
        cursor.execute("SELECT * FROM movies WHERE id = %s", (movie_id,))
        movie_raw = cursor.fetchone()
        
        if not movie_raw:
            flash("Movie not found!", "error")
            cursor.close()
            conn.close()
            return redirect(url_for('home'))
        
        # Normalize image path if present
        if len(movie_raw) > 5 and movie_raw[5]:
            movie_list = list(movie_raw)
            movie_list[5] = normalize_path(movie_raw[5])
            movie = tuple(movie_list)
        else:
            movie = movie_raw
        
        # Get available showtimes for this movie
        try:
            cursor.execute("""
                SELECT id, movie_id, show_date, show_time, total_seats, available_seats
                FROM showtimes 
                WHERE movie_id = %s AND show_date >= CURDATE() AND available_seats > 0
                ORDER BY show_date, show_time
            """, (movie_id,))
            showtimes = cursor.fetchall()
        except Error as e:
            print(f"Error fetching showtimes: {e}")
            showtimes = []
        
        cursor.close()
        conn.close()
        
        return render_template('movie_detail.html', movie=movie, showtimes=showtimes)
    except Error as e:
        flash(f"Error retrieving movie details: {e}", "error")
        if conn:
            conn.close()
        return redirect(url_for('home'))

@app.route('/showtimes')
def showtimes():
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return render_template('showtimes.html', showtimes=[])
    
    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            SELECT s.id, m.title as movie_title, s.show_date, s.show_time, 
                   s.available_seats, s.total_seats
            FROM showtimes s
            JOIN movies m ON s.movie_id = m.id
            ORDER BY s.show_date, s.show_time
        """)
        showtimes = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('showtimes.html', showtimes=showtimes)
    except Error as e:
        flash(f"Error retrieving showtimes: {e}", "error")
        if conn:
            conn.close()
        return render_template('showtimes.html', showtimes=[])

@app.route('/showtimes/add', methods=['GET', 'POST'])
def add_showtime():
    if request.method == 'POST':
        movie_id = request.form.get('movie_id')
        show_date = request.form.get('show_date')
        show_time = request.form.get('show_time')
        total_seats = request.form.get('total_seats', 100)
        
        if not movie_id or not show_date or not show_time:
            flash('All fields are required', 'error')
            return redirect(url_for('add_showtime'))
            
        conn = get_db_connection()
        if conn is None:
            flash("Database connection failed!", "error")
            return redirect(url_for('add_showtime'))
        
        try:
            cursor = conn.cursor()
            query = """
            INSERT INTO showtimes (movie_id, show_date, show_time, total_seats, available_seats) 
            VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (movie_id, show_date, show_time, total_seats, total_seats))
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Showtime added successfully!', 'success')
            return redirect(url_for('showtimes'))
        except Error as e:
            conn.rollback()
            flash(f"Error adding showtime: {e}", "error")
            if conn:
                conn.close()
            return redirect(url_for('add_showtime'))
    
    # Get all movies for dropdown
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return render_template('add_showtime.html', movies=[])
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies")
        movies = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('add_showtime.html', movies=movies)
    except Error as e:
        flash(f"Error retrieving movies: {e}", "error")
        if conn:
            conn.close()
        return render_template('add_showtime.html', movies=[])

@app.route('/showtimes/delete/<int:showtime_id>')
def delete_showtime(showtime_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return redirect(url_for('showtimes'))
    
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM showtimes WHERE id = %s", (showtime_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Showtime deleted successfully!', 'success')
    except Error as e:
        flash(f"Error deleting showtime: {e}", "error")
        if conn:
            conn.rollback()
            conn.close()
    
    return redirect(url_for('showtimes'))

@app.route('/book/<int:showtime_id>', methods=['GET', 'POST'])
def book_tickets(showtime_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return redirect(url_for('home'))
    
    try:
        cursor = conn.cursor()
        
        # Get showtime details
        try:
            cursor.execute("""
                SELECT s.id, s.movie_id, s.show_date, s.show_time, 
                       s.total_seats, s.available_seats, m.title
                FROM showtimes s
                JOIN movies m ON s.movie_id = m.id
                WHERE s.id = %s
            """, (showtime_id,))
            result = cursor.fetchone()
        except Error as e:
            print(f"Error fetching showtime details: {e}")
            flash("Error retrieving showtime details!", "error")
            cursor.close()
            conn.close()
            return redirect(url_for('home'))
        
        if not result:
            flash("Showtime not found!", "error")
            cursor.close()
            conn.close()
            return redirect(url_for('home'))
        
        showtime = result[:6]  # showtime data
        movie_title = result[6]  # movie title
        
        if request.method == 'POST':
            customer_name = request.form.get('customer_name')
            email = request.form.get('email')
            
            try:
                number_of_tickets = int(request.form.get('number_of_tickets', 1))
            except ValueError:
                flash('Number of tickets must be a valid number', 'error')
                return render_template('book_tickets.html', showtime=showtime, movie_title=movie_title)
            
            if not customer_name or not email or not number_of_tickets:
                flash('All fields are required', 'error')
                return render_template('book_tickets.html', showtime=showtime, movie_title=movie_title)
            
            # Check if enough seats are available
            if number_of_tickets > showtime[5]:  # showtime[5] is available_seats
                flash(f'Only {showtime[5]} seats available!', 'error')
                return render_template('book_tickets.html', showtime=showtime, movie_title=movie_title)
            
            # Begin transaction
            try:
                # Insert booking record
                cursor.execute("""
                    INSERT INTO bookings (showtime_id, customer_name, email, number_of_tickets)
                    VALUES (%s, %s, %s, %s)
                """, (showtime_id, customer_name, email, number_of_tickets))
                
                # Get the newly created booking ID
                booking_id = cursor.lastrowid
                
                # Update available seats
                cursor.execute("""
                    UPDATE showtimes
                    SET available_seats = available_seats - %s
                    WHERE id = %s
                """, (number_of_tickets, showtime_id))
                
                conn.commit()
                
                # Get the booking details to display in the ticket
                cursor = conn.cursor(pymysql.cursors.DictCursor)
                cursor.execute("""
                    SELECT b.id, m.title as movie_title, 
                           s.show_date, s.show_time, 
                           b.customer_name, b.email, b.number_of_tickets, 
                           b.booking_date
                    FROM bookings b
                    JOIN showtimes s ON b.showtime_id = s.id
                    JOIN movies m ON s.movie_id = m.id
                    WHERE b.id = %s
                """, (booking_id,))
                booking_raw = cursor.fetchone()
                
                if not booking_raw:
                    flash('Tickets booked successfully!', 'success')
                    return redirect(url_for('home'))
                
                # Format dates for display
                if isinstance(booking_raw['show_date'], str):
                    formatted_date = booking_raw['show_date']
                else:
                    formatted_date = booking_raw['show_date'].strftime('%Y/%m/%d')
                    
                # Fix timedelta formatting issue for show_time
                if isinstance(booking_raw['show_time'], str):
                    formatted_time = booking_raw['show_time']
                else:
                    # Handle both datetime and timedelta objects
                    if hasattr(booking_raw['show_time'], 'strftime'):
                        formatted_time = booking_raw['show_time'].strftime('%H:%M')
                    else:
                        # For timedelta objects
                        total_seconds = int(booking_raw['show_time'].total_seconds())
                        hours = total_seconds // 3600
                        minutes = (total_seconds % 3600) // 60
                        formatted_time = f"{hours:02d}:{minutes:02d}"
                    
                if isinstance(booking_raw['booking_date'], str):
                    booking_date = booking_raw['booking_date']
                else:
                    booking_date = booking_raw['booking_date'].strftime('%Y/%m/%d %H:%M')
                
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
                
                flash('Tickets booked successfully!', 'success')
                return render_template('ticket_confirmation.html', booking=booking)
            except Error as e:
                conn.rollback()
                flash(f"Error booking tickets: {e}", "error")
                return render_template('book_tickets.html', showtime=showtime, movie_title=movie_title)
        
        cursor.close()
        conn.close()
        return render_template('book_tickets.html', showtime=showtime, movie_title=movie_title)
    except Error as e:
        flash(f"Error retrieving showtime: {e}", "error")
        if conn:
            conn.close()
        return redirect(url_for('home'))

@app.route('/bookings')
def view_bookings():
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return render_template('bookings.html', bookings=[])
    
    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        # Get raw booking data with original date/time formats
        cursor.execute("""
            SELECT b.id, m.title as movie_title, 
                   s.show_date, s.show_time, 
                   b.customer_name, b.email, b.number_of_tickets, 
                   b.booking_date
            FROM bookings b
            JOIN showtimes s ON b.showtime_id = s.id
            JOIN movies m ON s.movie_id = m.id
            ORDER BY b.booking_date DESC
        """)
        bookings_raw = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Process the date formats manually
        bookings = []
        for booking in bookings_raw:
            # Format the date as YYYY/MM/DD
            if booking['show_date']:
                try:
                    if isinstance(booking['show_date'], str):
                        show_date = booking['show_date']
                    else:
                        show_date = booking['show_date'].strftime('%Y/%m/%d')
                except:
                    show_date = str(booking['show_date'])
            else:
                show_date = ""
                
            # Format the time as HH:MM
            if booking['show_time']:
                try:
                    if isinstance(booking['show_time'], str):
                        if ':' in booking['show_time']:
                            show_time = booking['show_time']
                        else:
                            show_time = booking['show_time']
                    else:
                        # Handle both datetime and timedelta objects
                        if hasattr(booking['show_time'], 'strftime'):
                            show_time = booking['show_time'].strftime('%H:%M')
                        else:
                            # For timedelta objects
                            total_seconds = int(booking['show_time'].total_seconds())
                            hours = total_seconds // 3600
                            minutes = (total_seconds % 3600) // 60
                            show_time = f"{hours:02d}:{minutes:02d}"
                except:
                    show_time = str(booking['show_time'])
            else:
                show_time = ""
                
            # Format booking date
            if booking['booking_date']:
                try:
                    if isinstance(booking['booking_date'], str):
                        booking_date = booking['booking_date']
                    else:
                        booking_date = booking['booking_date'].strftime('%Y/%m/%d %H:%M')
                except:
                    booking_date = str(booking['booking_date'])
            else:
                booking_date = ""
            
            # Create a new dict with formatted dates
            formatted_booking = {
                'id': booking['id'],
                'movie_title': booking['movie_title'],
                'formatted_date': show_date,
                'formatted_time': show_time,
                'customer_name': booking['customer_name'],
                'email': booking['email'],
                'number_of_tickets': booking['number_of_tickets'],
                'booking_date': booking_date
            }
            bookings.append(formatted_booking)
        
        return render_template('bookings.html', bookings=bookings)
    except Error as e:
        flash(f"Error retrieving bookings: {e}", "error")
        if conn:
            conn.close()
        return render_template('bookings.html', bookings=[])

@app.route('/delete_movie/<int:movie_id>')
def delete_movie(movie_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return redirect(url_for('home'))
    
    try:
        cursor = conn.cursor()
        
        # First, delete all bookings associated with this movie's showtimes
        cursor.execute("""
            DELETE b FROM bookings b
            JOIN showtimes s ON b.showtime_id = s.id
            WHERE s.movie_id = %s
        """, (movie_id,))
        
        # Next, delete all showtimes for this movie
        cursor.execute("DELETE FROM showtimes WHERE movie_id = %s", (movie_id,))
        
        # Finally, delete the movie
        cursor.execute("DELETE FROM movies WHERE id = %s", (movie_id,))
        
        conn.commit()
        flash("Movie and all associated data deleted successfully!", "success")
    except Error as e:
        conn.rollback()
        flash(f"Error deleting movie: {e}", "error")
    finally:
        if conn:
            cursor.close()
            conn.close()
    
    return redirect(url_for('home'))

@app.route('/ticket/<int:booking_id>')
def view_ticket(booking_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return redirect(url_for('bookings'))
    
    try:
        # Use DictCursor for better data access
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        
        # Get the booking details
        cursor.execute("""
            SELECT b.id, m.title as movie_title, 
                   s.show_date, s.show_time, 
                   b.customer_name, b.email, b.number_of_tickets, 
                   b.booking_date
            FROM bookings b
            JOIN showtimes s ON b.showtime_id = s.id
            JOIN movies m ON s.movie_id = m.id
            WHERE b.id = %s
        """, (booking_id,))
        booking_raw = cursor.fetchone()
        
        if not booking_raw:
            flash("Booking not found!", "error")
            cursor.close()
            conn.close()
            return redirect(url_for('bookings'))
        
        # Format dates for display
        if isinstance(booking_raw['show_date'], str):
            formatted_date = booking_raw['show_date']
        else:
            formatted_date = booking_raw['show_date'].strftime('%Y/%m/%d')
            
        # Fix timedelta formatting issue for show_time
        if isinstance(booking_raw['show_time'], str):
            formatted_time = booking_raw['show_time']
        else:
            # Handle both datetime and timedelta objects
            if hasattr(booking_raw['show_time'], 'strftime'):
                formatted_time = booking_raw['show_time'].strftime('%H:%M')
            else:
                # For timedelta objects
                total_seconds = int(booking_raw['show_time'].total_seconds())
                hours = total_seconds // 3600
                minutes = (total_seconds % 3600) // 60
                formatted_time = f"{hours:02d}:{minutes:02d}"
            
        if isinstance(booking_raw['booking_date'], str):
            booking_date = booking_raw['booking_date']
        else:
            booking_date = booking_raw['booking_date'].strftime('%Y/%m/%d %H:%M')
        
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
        
        cursor.close()
        conn.close()
        return render_template('ticket_confirmation.html', booking=booking)
    except Exception as e:
        flash(f"Error retrieving booking: {e}", "error")
        if conn:
            conn.close()
        return redirect(url_for('bookings'))

@app.route('/cancel_booking/<int:booking_id>')
def cancel_booking(booking_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed!", "error")
        return redirect(url_for('bookings'))
    
    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        
        # Get booking details to retrieve number of tickets and showtime_id
        cursor.execute("""
            SELECT showtime_id, number_of_tickets
            FROM bookings
            WHERE id = %s
        """, (booking_id,))
        booking = cursor.fetchone()
        
        if not booking:
            flash("Booking not found!", "error")
            cursor.close()
            conn.close()
            return redirect(url_for('bookings'))
        
        # Begin transaction
        try:
            # Update available seats in the showtime
            cursor.execute("""
                UPDATE showtimes
                SET available_seats = available_seats + %s
                WHERE id = %s
            """, (booking['number_of_tickets'], booking['showtime_id']))
            
            # Delete the booking
            cursor.execute("DELETE FROM bookings WHERE id = %s", (booking_id,))
            
            conn.commit()
            flash("Booking cancelled successfully. Your tickets have been refunded.", "success")
        except Error as e:
            conn.rollback()
            flash(f"Error cancelling booking: {e}", "error")
            
    except Error as e:
        flash(f"Error retrieving booking: {e}", "error")
    finally:
        if conn:
            cursor.close()
            conn.close()
    
    return redirect(url_for('bookings'))

if __name__ == '__main__':
    app.run(debug=True)
