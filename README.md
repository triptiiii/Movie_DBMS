# Movie Booking System

A web-based movie booking system built with Flask and MySQL that allows users to browse movies, view showtimes, and book tickets.

## Features

- **Movie Management**: Add, view, and delete movies with details and images
- **Showtime Management**: Schedule movie showtimes with date, time, and seating capacity
- **Ticket Booking**: Allow customers to book movie tickets for specific showtimes
- **Booking Management**: View all bookings with customer details
- **Seat Inventory**: Automatically update available seats after bookings
- **Ticket Display**: Generate ticket confirmation with movie and customer details

## Tech Stack

- **Backend**: Python with Flask
- **Database**: MySQL
- **Frontend**: HTML, CSS, Jinja2 Templates

## Database Schema (ER Diagram)

```
+-------------+       +---------------+       +-------------+
|   MOVIES    |       |   SHOWTIMES   |       |   BOOKINGS  |
+-------------+       +---------------+       +-------------+
| id (PK)     |       | id (PK)       |       | id (PK)     |
| title       |       | movie_id (FK) |------>| showtime_id |
| description |       | show_date     |       | customer_name|
| duration    |<------| show_time     |       | email       |
| release_date|       | total_seats   |       | number_of_tickets|
| image_path  |       | available_seats|       | booking_date|
+-------------+       +---------------+       +-------------+
```

## Setup Instructions

1. Clone the repository
```
git clone <repository-url>
cd movie_dbms
```

2. Create a virtual environment and install dependencies
```
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

3. Configure MySQL database
```
# Create a MySQL database named 'movie_booking'
# Update database connection details in app.py if necessary
```

4. Initialize the database
```
python create_table.py
```

5. Run the application
```
python app.py
```

6. Access the application at http://127.0.0.1:5000

## Usage

1. **Add Movies**: Navigate to "Add Movie" to add new movies with details and poster images
2. **Manage Showtimes**: Add showtimes for movies with date, time, and seating capacity
3. **Book Tickets**: Select a movie, choose a showtime, and book tickets by providing customer details
4. **View Bookings**: See all bookings with customer and movie information

## Project Structure

- `app.py`: Main Flask application with routes and logic
- `static/`: Static assets (CSS, images)
- `templates/`: HTML templates
- `uploads/images/`: Uploaded movie poster images

## License

This project is open-source and available under the MIT License. 