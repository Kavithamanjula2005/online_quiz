from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = "your-secret-key-change-this-in-production"  # Change in production
app.config['SESSION_TYPE'] = 'filesystem'

# Database initialization function
def init_db():
    """Create database and users table if they don't exist"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

# Initialize database
init_db()

# Home route - Redirects to login
@app.route('/')
def home():
    """Home page - redirect to login if not logged in, else to quiz"""
    if 'user' in session:
        return redirect('/quiz')
    return render_template('login.html')

# Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Validate input
        if not username or not password:
            flash('Username and password are required!', 'error')
            return render_template('register.html')
        
        # Hash the password
        hashed_password = generate_password_hash(password)
        
        try:
            # Insert user into database
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            conn.commit()
            conn.close()
            
            flash('Registration successful! Please login.', 'success')
            return redirect('/')
            
        except sqlite3.IntegrityError:
            flash('Username already exists! Please choose another.', 'error')
            return render_template('register.html')
        except Exception as e:
            flash('An error occurred. Please try again.', 'error')
            print(f"Error: {e}")
            return render_template('register.html')
    
    # GET request - show registration form
    return render_template('register.html')

# Login route
@app.route('/login', methods=['POST'])
def login():
    """Handle user login"""
    username = request.form['username']
    password = request.form['password']
    
    # Validate input
    if not username or not password:
        flash('Username and password are required!', 'error')
        return redirect('/')
    
    try:
        # Check user credentials
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        
        # Verify password
        if user and check_password_hash(user[2], password):
            session['user'] = username
            session.permanent = True  # Session lasts for 31 days by default
            flash(f'Welcome back, {username}!', 'success')
            return redirect('/quiz')
        else:
            flash('Invalid username or password!', 'error')
            return redirect('/')
            
    except Exception as e:
        flash('Login failed. Please try again.', 'error')
        print(f"Login error: {e}")
        return redirect('/')

# Quiz route - Protected page
@app.route('/quiz')
def quiz():
    """Display quiz page - only accessible when logged in"""
    if 'user' in session:
        return render_template('quiz.html', username=session['user'])
    else:
        flash('Please login to access the quiz!', 'error')
        return redirect('/')

# Result route - Protected page
@app.route('/result', methods=['POST'])
def result():
    """Calculate and display quiz results"""
    if 'user' not in session:
        flash('Please login to submit quiz!', 'error')
        return redirect('/')
    
    # Calculate score
    score = 0
    total_questions = 10
    
    # Question 1
    if request.form.get('q1') == 'Python':
        score += 1
    
    # Question 2
    if request.form.get('q2') == 'HTML':
        score += 1
    
    # Question 3
    if request.form.get('q3') == 'CSS':
        score += 1
    
    # Question 4
    if request.form.get('q4') == 'Python':
        score += 1
    
    # Question 5
    if request.form.get('q5') == 'Guido van rossum':
        score += 1
    
    # Question 6
    if request.form.get('q6') == 'comment2':
        score += 1
    
    # Question 7
    if request.form.get('q7') == 'comment2':
        score += 1
    
    # Question 8
    if request.form.get('q8') == 'comment1':
        score += 1
    
    # Question 9
    if request.form.get('q9') == 'comment2':
        score += 1
    
    # Question 10
    if request.form.get('q10') == 'comment1':
        score += 1
    
    # Calculate percentage
    percentage = (score / total_questions) * 100
    
    return render_template('result.html', 
                         score=score, 
                         total=total_questions,
                         percentage=percentage)

# Logout route
@app.route('/logout')
def logout():
    """Handle user logout"""
    session.pop('user', None)
    flash('You have been logged out successfully!', 'success')
    return redirect('/')

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    return render_template('login.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    """Handle 500 errors"""
    return "Internal Server Error", 500

if __name__ == '__main__':
    # Create templates and static folders if they don't exist
    if not os.path.exists('templates'):
        os.makedirs('templates')
    if not os.path.exists('static'):
        os.makedirs('static')
    
    # Run the app
    app.run(debug=True, host='127.0.0.1', port=5000)