-- Create the database
CREATE DATABASE IF NOT EXISTS college_event_system;
USE college_event_system;

-- USER table
CREATE TABLE User (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    role ENUM('student', 'organizer', 'admin') NOT NULL
);

-- STUDENT table
CREATE TABLE Student (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    reg_no VARCHAR(50),
    FOREIGN KEY (user_id) REFERENCES User(user_id) ON DELETE CASCADE
);

-- ORGANIZER table
CREATE TABLE Organizer (
    organizer_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    department VARCHAR(100),
    approved BOOLEAN DEFAULT FALSE,              -- ✅ Added column here
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES User(user_id) ON DELETE CASCADE
);

-- VENUE table
CREATE TABLE Venue (
    venue_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    capacity INT
);

-- EVENT_CATEGORY table
CREATE TABLE Event_Category (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100)
);

-- EVENT table
CREATE TABLE Event (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    description TEXT,
    event_date DATE,
    event_time TIME,
    venue_id INT,
    organizer_id INT,
    category_id INT,
    FOREIGN KEY (venue_id) REFERENCES Venue(venue_id),
    FOREIGN KEY (organizer_id) REFERENCES Organizer(organizer_id),
    FOREIGN KEY (category_id) REFERENCES Event_Category(category_id)
);

-- EVENT_REGISTRATION table
CREATE TABLE Event_Registration (
    registration_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    event_id INT,
    date_registered DATE DEFAULT (CURRENT_DATE),
    FOREIGN KEY (student_id) REFERENCES Student(student_id),
    FOREIGN KEY (event_id) REFERENCES Event(event_id)
);

-- FEEDBACK table
CREATE TABLE Feedback (
    feedback_id INT AUTO_INCREMENT PRIMARY KEY,
    registration_id INT,
    rating INT CHECK(rating BETWEEN 1 AND 5),
    comments VARCHAR(255),
    FOREIGN KEY (registration_id) REFERENCES Event_Registration(registration_id)
);
