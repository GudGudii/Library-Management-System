from application.database import db
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy import create_engine,text, event
from sqlalchemy.orm import sessionmaker

engine=create_engine("sqlite:///mydb1.db")
Session = sessionmaker(bind=engine)

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    password = db.Column(db.String(80), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    role = db.Column(db.String(80), nullable=False)


    requests = db.relationship('Request', backref='user', lazy=True)

    def count_requested_books(self):
        return len(self.requests)
    
    def has_requested_book(self, book_id):
        """
        Check if the user has requested the book with the given book_id.
        """
        for request in self.requests:
            if request.book_id == book_id and request.status == 'approved' \
               and request.issue_date is not None and request.return_date is not None \
               and datetime.now().strftime('%Y-%m-%d') <= request.issue_date.strftime('%Y-%m-%d') \
               and datetime.now().strftime('%Y-%m-%d') <= request.return_date.strftime('%Y-%m-%d'):
                return True
        return False
    def __repr__(self):
        return f'<User {self.username}>'


class Section(db.Model):
    section_id = db.Column(db.Integer, primary_key=True)
    section_name = db.Column(db.String(80), nullable=False)
    date_created=db.Column(db.DateTime,nullable=False,default=datetime.utcnow)
    description=db.Column(db.Text)
    
    books = db.relationship('Books', backref='section', lazy=True)


class Books(db.Model):
    book_id = db.Column(db.Integer, primary_key=True)
    book_name = db.Column(db.String(80), nullable=False)
    book_content = db.Column(db.String(500), nullable=False)
    book_author = db.Column(db.String(80), nullable=False)
    book_image = db.Column(db.String(200), nullable=False)
    
    requested = db.Column(db.Boolean, default=False)
    book_pdf= db.Column(db.String(200), nullable=False)
   
    section_id = db.Column(db.Integer, db.ForeignKey('section.section_id'))


class Request(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.book_id'), nullable=False)
    # user_id = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')
    issue_date = db.Column(db.Date)
    return_date = db.Column(db.Date)
    
    book = db.relationship('Books', backref='requests')

