# Python-Back-end-projects-portfolio
This repository contains various backend-focused Python projects that emphasizes relational database design lightweight and high-performance web application development as well as backend security. It ranges from data management systems to password managers to demonstrate practical knowledge application in secure backend development by showing attention to detail, creative, analytical thinking and problem solving skills

# Concepts

- Object-Oriented-Programming (objects, classes, attributes, methods, inheritance as core of OOP      design)
- Modular and maintainable code design
- Error handling (try, except statements) in database, lightweight and high-performance web           application development
- Loop implementation (while, for) to ensure smooth database runtime
- Formatted console output for displaying data in the terminal
- Database schema design for structured data storage
- Structured data storage support by implementing appropriate SQL data types such as string,          integer, float within SQLAlchemy ORM databases
- CRUD operations for efficient database record management
- ORM models and table relationships implementation to ensure scalable data management operations     within SQLAlchemy ORM database
- ORM-based parameterized queries usage to eliminate SQL injection attacks in SQLAlchemy ORM          database
- Backend logic fundamentals such as app routing, request handling, HTTP methods usage in             lightweight and high performance web app development with Flask and FastAPI
- Asynchronous endpoints usage in high performance web app development with Fast API
- Secure user login credentials management such as password storing and hashing with Werkzeug,        Passlib and bcrypt
- Sensitive data security such as bank account, debit card and shipping address information by        applying authenticated symmetric data encryption and cryptographic hashing in password managers development with              cryptography.Fernet and SHA-256

# 1. Database-driven SQLAlchemy book library data management system

Real-world academic database-driven  project 

Type: Object-oriented book library data management system

Focus: OOP, structured database design

# 1.1 Description:

A class-based book library data management system for managing borrowed and returned books info
that simulates real world book data management operations by using structured object relationships

# 1.2 Key features added:

- Applied class-based architecture for structured and maintainable code design
- Applied core Python data types to display data in the terminal
- Applied control flow (while, for loops to execute program repeatedly) 
- Implemented exception handling for database operations to prevent potential errors
  and improve data management system reliability 
- Performed CRUD operations for data storage, retrieval, update and deletion
- Implemented ORM models and relationships between the objects to support scalable data management           operations 

# 2. Front-end and back-end-driven company activity, developers workplace data management and task tracking system

Real world personal full-stack project 

Type: Object-Oriented Programming and front-end based employees data management and task tracking system

Focus: OOP, structured database design, app routing, request handling, template rendering, user interface and webpage development 

# 2.1 Description:

A class-based company, employee data management and task tracking system for managing and securing company and developer records. Also it tracks task progress and it is designed to simulate real-world company activity that focuses on employee data management, task tracking and security operations by using structured object relationships and backend logic combined with friendly UI.

# 2.2 Key features added:

- Applied class-based architecture to maintain and structure Python code design
- Applied core Python data types to display employee data in the terminal
- Applied control flow (while, for loops to execute program repeatedly) 
- Implemented exception handling for database operations to prevent potential errors
  and improve data management system reliability 
- Performed CRUD operations for employee records storage, retrieval, update and deletion
- Implemented SQLAlchemy ORM models and table relationships for scalable and secure employee data           management operations 
- Eliminated SQL injection risks by applying ORM-based parameterized queries to protect employee usernames and passwords
- Used backend logic by implementing Flask routing, templates rendering, request handling by          developing lightweight task tracking application to support backend web operations
- Implemented Flask-SQLAlchemy ORM models and table relationships to support scalable task tracking application data          management operations  
- Applied HTTP methods such as GET and POST to retrieve and submit task info within Flask web         application
- Managed secure user login credentials by implementing password hashing with Werkzeug within         SQLAlchemy and Flask-SQLAlchemy databases
- Implemented Flask-SQLAlchemy database seeding with structured string, integer and float data for    tracking app backend testing workflows within task tracking application
- Developed task tracking application front-end functionality and UI features by applying
  HTML & CSS webpage layout and responsive design 


# 2.3 Project structure

- roles.py – defines employee roles, experience and personal information
- company.py – manages company data
- sensitive_data_protection.py – handles personal user data security logic within SQLAlchemy          database 
- secure_user_login.py - manages secure user login credentials within SQLAlchemy database by          implementing password hashing with Werkzeug
- app_login.py - manages secure web application user login credentials within Flask task tracking     application 
- task_manager.py - tracks task progress and updates by using backend logic of task tracking          application 
- task_manager.html - creates web application page layout
- task_manager.css - creates simple web application page design

# 3. FastAPI and SQLalchemy-driven plumbing inventory stock, customer data management and order status tracking system

Real-world personal backend-driven project

Type: Backend and database-driven high performance online shopping application

Focus: OOP, structured database design, app routing, request handling, backend security 

# 3.1. Description:

A high performance application-driven and database-integrated project to reinforce object-oriented-programming practical knowledge and develop asynchronous programming fundamentals in high performance web application development to simulate online shop and customer activity

# 3.2. Key features added:

- Applied FastAPI routing to organize shopping app structure and backend logic
- Applied asynchronous endpoints for structured high-performance web application design
- Applied HTTP methods such as GET and POST to retrieve and submit customer info
- Supported scalable item stock data management operations within FastAPI-SQLAlchemy by               implementing SQLAlchemy ORM models and table relationships 
- Managed secure customer login credentials by implementing passsword hashing with bcrypt and         Passlib 
- Implemented cryptography.Fernet authenticated symmetric encryption to secure credit card and   shipping address info within an online shopping application 
- Implemented FastAPI-SQLAlchemy database seeding with structured string, integer and float data      for tracking shopping app backend testing workflows within online plumbing equipment store          data management system

# 3.3. Project structure:

- main page.py - handles web app page logic
- customer account.py - handles customer personal info
- bank card.py - encrypts debit card data 
- items cart.py - handles ordered items quantity logic 
- orders.py - handles current order status logic
- shipment.py - handles package tracking logic
- data.py - manages plumbing equipment current stock data

# 4. Password manager

Real world personal backend security project 

Type: Backend security project

Focus: OOP, secure login credentials management, backend security 

4.1 # Description:
A simple password manager that demonstrates backend security fundamentals such as secure sensitive data and login credentials management and storage by implementing authenticated symmetric encryption, password hashing, cryptographic hashing as well as SQLAlchemy ORM models and table relationships

# 4.2 Key features added:

- Built a password manager to store customer login, debit card and personal information
- Implemented Fernet 128-bit authenticated symmetric encryption and SQLAlchemy ORM models to securely manage user identity and debit card data
- Supported user authentication by implementing Passlib, bcrypt password hashing along with
  SHA-256 cryptographic hashing
- Applied core OOP fundamentals within SQLAlchemy to design structured ORM models and table relationships for scalable data management operations 
- Applied core Python data types within OOP classes for password-data management and implemented      formatted console output to display data in the terminal.

# 4.3. Project structure 

- main.py - handles user login info
- debit card,py - encrypts debit card details
- identity.py - encrypts user personal info
- models.py - stores encrypted data in database

# 5. Tech Stack
- Python (data types, formatted console output, control flow, error handling)
- OOP (classes, attributes and its initialisation, inheritance, encapsulation that structures         database, lightweight web application and password managers design)
- SQLAlchemy ORM (database schema design, table and object relationships, CRUD operations, ORM-       based parameterized queries to eliminate SQL injection attacks)
- Flask (backend logic, HTTP methods, app routing, request handling, template rendering)
- FastAPI (backend logic, HTTP methods, app routing, request handling, asynchronous endpoints)
- Werkzeug, Passlib, bcrypt, SHA-256 (password hashing, cryptographic hashing)
- cryptography.Fernet - (authenticated symmetric encryption) 
 
 

