import os
from datetime import datetime
from flask import redirect, request, render_template, flash, session, current_app as app
from flask_login import LoginManager, login_user, login_required, logout_user,current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from application.database import db
from application.models import *
from application.config import *


login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.query(User).get(int(user_id))


@app.route("/user_signup", methods=['GET', 'POST'])
def user_signup():
    if request.method == 'POST':
        password = request.form.get('password')
        username = request.form.get('username')
        role = request.form.get('role', 'user') 
       
        existing_user = User.query.filter_by(username=username).first()

        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
    
        elif username and password:
            hashed_password = generate_password_hash(password)
            user = User(username=username, password=hashed_password, role=role)
            db.session.add(user)
            db.session.commit()
            flash('User registered successfully', 'success')
            return redirect("/login")
        else:
            flash('Invalid username or password', 'danger')

    return render_template("user_signup.html")


@app.route("/librarian_signup", methods=['GET', 'POST'])
def librarian_signup():
    if request.method == 'POST':
        password = request.form.get('password')
        username = request.form.get('username')
        role = request.form.get('role', 'librarian')  

        existing_user = User.query.filter_by(username=username).first()

        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
        
        elif username and password:
            hashed_password = generate_password_hash(password)
            user = User(username=username, password=hashed_password, role=role)
            db.session.add(user)
            db.session.commit()
            flash('Librarian registered successfully', 'success')
            return redirect("/login")
        else:
            flash('Invalid username or password', 'danger')

    return render_template("librarian_signup.html")


@app.route("/login", methods=['GET', "POST"])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):  
            session['username'] = username
            session['user_id'] = user.id
            login_user(user)
            if user.role == 'librarian':
                flash('Login Successfully as librarian', 'success')
                return redirect('/librarian_dashboard')
            elif user.role == 'user':
                flash('Login Successfully as user', 'success')
                return redirect('/user_dashboard')
        else:
            flash('Invalid Username or Password', 'danger')

    return render_template("login.html")



@app.route("/logout")
def logout():
    session.pop('username', None)
    session.pop('user_id', None)
    return redirect('/login')  

@app.route("/")
def home():
    if not session.get('username'):
        return redirect('/user_signup')
    return render_template("home.html")


@app.route("/user_dashboard")
@login_required
def user_dashboard():
    user_id = session.get('user_id')
    username=session.get('username')
    user = User.query.get(user_id)
    sections = Section.query.all()
    books = Books.query.all()
    user_id = session.get('user_id')
    requests = Request.query.filter_by(user_id=user_id).all()
    print(requests)
    current_time = datetime.now()
    
    return render_template("user_dashboard.html", user=user,username=username, books=books,sections=sections, requests=requests, current_time=current_time)


@app.route("/librarian_dashboard")
@login_required
def librarian_dashboard():
    sections=Section.query.all()
    pending_requests=Request.query.filter_by(status='pending').all()
    data=[]
    data1={}
    for  item in pending_requests:
        book=Books.query.filter_by(book_id=item.book_id).one()
        user=User.query.filter_by(id=item.user_id).one()
        data1={
            'book_id':item.book_id,
            'user_id':item.user_id,
            'book_name':book.book_name,
            'user_name':user.username,
            'status':item.status,
            'id':item.id

        }
        data.append(data1)
    return render_template("librarian_dashboard.html",sections=sections,pending_requests=data)




#================ CRUD FOR SECTION ==================================

@app.route("/create/section", methods=['GET','POST'])
@login_required
def Create_section():
    if current_user.role=='librarian':
        if request.method=='POST':
            section_name = request.form.get('section_name')
            description = request.form.get('description')

            section=Section(section_name=section_name,description=description)
            db.session.add(section)
            db.session.commit()
            
            return redirect ("/librarian_dashboard")
        return render_template("add_section.html")
    else:
        return render_template('403.html')



@app.route("/update_section/<int:section_id>",methods=['GET','POST'])
def update_section(section_id):
    
    if current_user.role=='librarian':
        section=Section.query.get(section_id)
        
        if request.method=='POST':
            if section:
                section.section_name=request.form.get('section_name')
                section.description=request.form.get('description')

                db.session.commit()
                flash('Section Update Successfully','success')
                return redirect ('/librarian_dashboard')

            else:
                flash('Section not found','danger')

        return render_template('update_section.html', section=section)
    else:
        return render_template('403.html')


@app.route('/delete_section/<section_id>', methods=['POST'])
def delete_section(section_id):
    if current_user.role=='librarian':
        section = Section.query.get(section_id)
        if section:
            db.session.delete(section)
            db.session.commit()
            flash('Section deleted successfully', 'success')
        else:
            flash('Section not found', 'danger')
        return redirect('/librarian_dashboard')
    else:
        return render_template('403.html')
    
       
UPLOAD_IMAGE = os.path.join('static', 'images')
UPLOAD_FOLDER = os.path.join('static', 'file')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['UPLOAD_IMAGE'] = UPLOAD_IMAGE

@app.route("/create/section/<int:section_id>/add_books", methods=['GET', 'POST'])
def add_books(section_id):
    
    if current_user.role=='librarian':
        section = Section.query.get(section_id)
        
        if request.method == 'POST':
            # Get form data
            book_name = request.form.get('book_name')
            book_content = request.form.get('book_content')
            book_author = request.form.get('book_author')
            
            file_path=None
            image_path=None
            
            if 'book_image' in request.files:

                image = request.files['book_image']
                if image:
                    image_filename = secure_filename(image.filename)
                    image_path = os.path.join(app.config['UPLOAD_IMAGE'], image_filename)
                    image.save(image_path)
                else:
                    image_path = None
            else:
                image_path = None


            # Handle file upload
            if 'book_pdf' in request.files:
                
                file = request.files['book_pdf']
                
                if file :
                    
                    filename = secure_filename(file.filename)
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(file_path)
                else:
                    file_path = None
            else:
                file_path = None

            # Create a new book entry
            if section:
                book_add = Books(
                    book_name=book_name,
                    book_content=book_content,
                    book_author=book_author,
                    section_id=section_id,
                    book_image=image_path,
                    book_pdf=file_path
                )
                db.session.add(book_add)
                db.session.commit()

                flash('Book added successfully!', 'success')

                return redirect("/user_dashboard")

            else:
                flash('Section not found', 'danger')
                return redirect("/create/section")

        return render_template('add_books.html', section=section)
    else:
        return render_template('403.html')

#=============== CRUD FOR BOOKS =============================

@app.route('/Book_detail/<int:book_id>')
def book_detail(book_id):
    book_detail = Books.query.get(book_id)
    sections = Section.query.all()
    is_librarian = current_user.role == 'librarian' if current_user.is_authenticated else False
    return render_template('Book_detail.html', sections=sections, book_detail=book_detail, is_librarian=is_librarian)


@app.route('/delete_book/<int:book_id>', methods=['POST'])
def delete_book(book_id):
    if current_user.role == 'librarian':
        book = Books.query.get(book_id)
        if book:
            db.session.delete(book)
            db.session.commit()
            flash('Book deleted successfully', 'success')
        else:
            flash('Book not found', 'danger')

        return redirect('/librarian_dashboard')  
    else: 
        return render_template('403.html')

UPLOAD_IMAGE = os.path.join('static', 'images')
UPLOAD_FOLDER = os.path.join('static', 'file')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['UPLOAD_IMAGE'] = UPLOAD_IMAGE

@app.route('/update_book/<int:book_id>', methods=['GET', 'POST'])
def update_book(book_id):
    if current_user.role == 'librarian':
        book = Books.query.get(book_id)
        
        if request.method == 'POST':
            
            file_path = None
            image_path = None
            
            if 'book_image' in request.files:
                image = request.files['book_image']
                if image:
                    image_filename = secure_filename(image.filename)
                    image_path = os.path.join(app.config['UPLOAD_IMAGE'], image_filename)
                    image.save(image_path)
            
            if 'book_pdf' in request.files:
                file = request.files['book_pdf']
                if file:
                    filename = secure_filename(file.filename)
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(file_path)
            
            book.book_name = request.form.get('book_name')
            book.book_content = request.form.get('book_content')
            book.book_author = request.form.get('book_author')
            book.book_image = image_path
            book.book_pdf = file_path
                                    
            db.session.commit()
            return redirect('/user_dashboard')

        return render_template('update_books.html', book=book)
           
    else:
        return render_template('403.html')




@app.route("/Display_books_by_section/<int:section_id>")
def display_books(section_id):
    if current_user.role == 'librarian':
        books = Books.query.filter_by(section_id=section_id).all()
        sections=Section.query.all()
        return render_template('Display_Books_by_section.html', books=books,sections=sections)
    else:
        return render_template('403.html'), 403

#===================== Search functionality for e-books ==============

@app.route("/search_query", methods=['GET', 'POST'])
def search_query():
    books = None

    if request.method == 'POST':
        search_query = request.form.get('search_query')
        search_criteria = request.form.get('search_criteria')

        print("Search Query:", search_query)
        print("Search Criteria:", search_criteria)
        books=None

        if search_query and search_criteria:
            if search_criteria == "author":
                
                books = Books.query.filter(Books.book_author.ilike(f'%{search_query}%')).all()
                
            
            elif search_criteria == "section":
                
                section = Section.query.filter(Section.section_name.ilike(f'%{search_query}%')).all()

                if section:
                    books=[]
                    for item in section:
                        books1=Books.query.filter_by(section_id=item.section_id).all()
                        if books1:
                         books.extend(books1)
                    
        sections = Section.query.all()
        
    return render_template("search_query.html",books=books,sections=sections)


    
    
@app.route("/category_search/<int:section_id>")
def category_search(section_id):
    
    books=Books.query.filter(Books.section_id==section_id).all()
    sections=Section.query.all()
    username=session.get('username')
    for book in books:
        print(book.book_image)
    return render_template("category_search.html",username=username, books=books,sections=sections)



#================= General Librarian functionalities =========================

@app.route("/librarian_dashboard/<int:id>/approve_request", methods=['POST'])
def approve_request(id):
    if current_user.role=='librarian':
        request = Request.query.filter_by(id=id).one_or_none()
        if request:
            request.status = 'approved'
            db.session.commit()
            flash('Request approved successfully.', 'success')
        else:
            flash('Request not found.', 'danger')

        return redirect('/librarian_dashboard')
    else:
        return render_template('403.html')


@app.route("/librarian_dashboard/<int:id>/reject_request", methods=['POST'])
def reject_request(id):

    if current_user.role == 'librarian':
        request = Request.query.get(id)

        if request:
            book_id = request.book_id
            book = Books.query.get(book_id)
            if book:
                book.requested = False
                db.session.commit()

            request.status = 'rejected'
            db.session.commit()
            flash('Request rejected successfully.', 'success')
        else:
            flash('Request not found.', 'danger')

        return redirect('/librarian_dashboard')
    else:
        return render_template('403.html')
    

#================= General User functionalities =========================

@app.route("/user_dashboard/<int:book_id>/request_book", methods=['POST'])
def request_book(book_id):
    
    if current_user.role=='user':
        user_id = session.get('user_id')
        book=Books.query.get(book_id)

        if request.method=='POST':
            user_id=session.get('user_id')
            
            new_request=Request(book_id=book_id,user_id=user_id,
                                status='pending')
            db.session.add(new_request)
            db.session.commit()

            if not book.requested:
                book.requested=True
                db.session.commit()

            return redirect('/user_dashboard')
    else:
        return render_template('403.html')

@app.route("/user_dashboard/<int:book_id>/request_access", methods=['POST'])
def request_access(book_id):
    
    if current_user.role=='user':
        book = Books.query.get(book_id)
        if book:
            issue_date = datetime.strptime(request.form.get('issue_date'), '%Y-%m-%d').date()
            return_date = datetime.strptime(request.form.get('return_date'), '%Y-%m-%d').date()
            user_id = session.get('user_id')

            new_request = Request(book_id=book_id, user_id=user_id, status='approved', issue_date=issue_date, return_date=return_date)
            db.session.add(new_request)
            db.session.commit()

            book.requested = True
            db.session.commit()

            flash('Access requested successfully!', 'success')
        else:
            flash('Book not found', 'danger')

        return redirect('/user_dashboard')
    else:
        return render_template('403.html')
    
#=============== INPUT Dates FORM ==============================

@app.route("/open_form/<book_id>", methods=["POST"])
def open_form(book_id):
    
    return render_template("dates.html", book_id=book_id)
