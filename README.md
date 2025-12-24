
# Library Management System


The Library Management System is a multi-user web application that allows users to explore and read Books pdf. Similarly, Librarian can register and list their Books on it. The Rest APIs for Books, Sections and user are also developed which follows the OpenAPI specifications.

## Technologies Used:
* Python – Python is the primary programming language used for developing app
* HTML/CSS – For creating web pages and styling them
* Jinja2 – Used for displaying data dynamically in HTML pages
* Bootstrap – It is a CSS framework, we used for making pages visually appealing
* SQLite- Serves as the database for the application
* Python Flask – Serves as the web framework for the app, it utilizes the following libraries. 
* Flask-Restful – Used for developing Restful APIs
    * Flask-SQLAlchemy – For creating models that allows application to interact with database
    * Flask-CORS – Used for allowing cross-origin requests for APIs
    * Flask-Login – Used for implementing login functionality to the application
    * Flask-JWT-Extended – Used for implementing token-based authentication for API end points

## API Design:
The APIs are designed using Flask-Restful for performing CRUD on books, sections, and user tables. We used the flask-jwt-extended package for implementing authentication and authorization on API endpoints. For more details, please refer to the openapi.yaml file.

## Architecture and Features:
The application follows the standard MVC architecture. The View of the application is created using HTML/CSS, and Bootstrap. The Controller is created using Python and Flask. Models are the Python classes that map with SQLite database tables using the Flask-SQLAlchemy ORM library.
The features of the application are as follows-
* Signup and Login for User and Librarian
* An Librarian can view, create, update, and delete a Books or Sections
* A user can view book details and requested for book_pdf . Users can search for a Books or Sections 
* Search feature is implemented and allow searching by book author , section name
* APIs for performing CRUD on Books, Sections, and user tables. The endpoints are protected using JSON Web Token 
* Frontend as well as backend validation on APIs of input fields before storing/ selecting from the database


## Instructions to Run the Application
* Open your terminal
* cd into the directory where app.py is located
* Use ```python -m venv .venv``` to create the virtual environment
* Once created use ``` .venv\Scripts\activate``` this will activate virutal environment
* Next execute the ```pip install -r requirements.txt``` this will install all the packages required for running the application
* Finally run the app using ```python app.py```


