from flask_restful import Resource,reqparse,fields,marshal_with,request
from application.models import Section,User,Books
from flask_jwt_extended import get_jwt_identity,create_access_token, jwt_required
from werkzeug.security import generate_password_hash, check_password_hash
from application.validation import NotFoundError,DuplicationError,BusinessValidationError,NotAuthorizedError
from application.database import *
from flask import current_app as app
import os
from datetime import datetime
from werkzeug.utils import secure_filename


def get_user_role():
    current_user=get_jwt_identity()
    user=User.query.filter_by(username=current_user).first()
    return user.role


#==================================USER API============================

create_user_parser=reqparse.RequestParser()
create_user_parser.add_argument("username")
create_user_parser.add_argument("password")
create_user_parser.add_argument("role")



class User_signup(Resource):
    def post(self):
        args = create_user_parser.parse_args()
        username = args.get("username", None)
        password = args.get("password", None)
        role = args.get("role", None)

        if not username:
            raise BusinessValidationError(400, "UBE001", "Username is required")
        user_name = User.query.filter_by(username=username).first()
        if user_name:
            raise DuplicationError(400, "UBE002", "User already exists")
        if not password:
            raise BusinessValidationError(400, "UBE003", "Invalid password. Whitespace are not allowed.")
        if not role:
            raise BusinessValidationError(400, 'UBE004', 'Role is required')
        if role not in ['user', 'librarian']:
            raise BusinessValidationError(400, 'UBE005', 'Invalid role type')
        hashed_password = generate_password_hash(password)
        try:
            user = User(username=username, password=hashed_password, role=role)
            db.session.add(user)
            db.session.commit()
            return "User account created successfully", 201
        except Exception as e:
            return {"Error": str(e)}, 500


create_user_login_parser = reqparse.RequestParser()
create_user_login_parser.add_argument("username")
create_user_login_parser.add_argument("password")
    
class UserLogin(Resource):
    def post(self):
        args = create_user_login_parser.parse_args()
        username = args.get("username", None)
        password = args.get("password", None)
        
        if not username or not password:
            return "Username and password are required", 400
        
        user = User.query.filter_by(username=username).first()

        if user:
            hashed_password = user.password
            is_valid_password = check_password_hash(hashed_password, password)
            if is_valid_password:
                access_token = create_access_token(identity=user.username)
                return {'access_token': access_token}, 200
            else:
                return "Authentication failed! Invalid password.", 401
        else:
            return 'User not found!', 401

#=============================SECTION API=======================================

section_fields={'section_id':fields.Integer,
                'section_name':fields.String,
                'description':fields.String}


create_section_parser=reqparse.RequestParser()
create_section_parser.add_argument("section_name")
create_section_parser.add_argument("description")


update_section_parser=reqparse.RequestParser()
update_section_parser.add_argument("section_name")
update_section_parser.add_argument("description")


class SectionAPI(Resource):
    @marshal_with(section_fields)
    def get(self,section_id):
        section = Section.query.filter(Section.section_id == section_id).first()
        if section:
            return section,200
        else:
            return {'message': 'Section not found'}, 404


        
class SectionAPI(Resource):
    @marshal_with(section_fields)
    
    def put(self, section_id):
        # if get_user_role() == 'librarian':
            args = update_section_parser.parse_args()
            section_name = args.get('section_name', None)
            description = args.get('description', None)
            section = Section.query.filter_by(section_id=section_id).first()

            if not section:
                raise NotFoundError(404, 'Section not found')

            if section_name:
                section.section_name = section_name

            if description:
                section.description = description

            db.session.commit()
            return section, 200
        # else:
        #     raise NotAuthorizedError(403, 'Access Denied')


   



    
    def delete(self,section_id):
        # if get_user_role=='librarian':
            
            section = Section.query.get(section_id)
            if section:
                db.session.delete(section)
                db.session.commit()
                return 200,'Successfully Deleted'
            else: 
                raise NotFoundError(status_code=400,error_message='Section Not Found')
            
        # else:
        #     raise NotAuthorizedError(status_code=404,error_message='Access Denied')



    @marshal_with(section_fields)
    
    def post(self):
        # if get_user_role=='librarian':
            args=create_section_parser.parse_args()
            section_name=args.get('section_name',None)
            description=args.get('description',None)
            if not section_name :
                 raise BusinessValidationError(400,'SBE001','Section name required')
            if not description:
                raise BusinessValidationError(400,'SBE002','Section description reqired')
            try:
                section=Section(section_name=section_name,description=description)
                db.session.add(section)
                db.session.commit()
                return 201,'Successfully created'
            except Exception as e:
                return {"error": str(e)},500

        # else:
        #     raise NotAuthorizedError(status_code=403,error_message='Access Denied')


#=============================BOOK API====================================================

book_fields={
    'book_id':fields.Integer,
    'book_name':fields.String,
    'book_content':fields.String,
    'book_author':fields.String,
    'book_image':fields.String,
    'book_pdf':fields.String,
    'section_id':fields.Integer
}

create_book_parser=reqparse.RequestParser()
create_book_parser.add_argument("book_name")
create_book_parser.add_argument("book_content")
create_book_parser.add_argument("book_author")
create_book_parser.add_argument("book_image")
create_book_parser.add_argument("book_pdf")


update_book_parser=reqparse.RequestParser()
update_book_parser.add_argument("book_name")
update_book_parser.add_argument("book_content")
update_book_parser.add_argument("book_author")
update_book_parser.add_argument("book_image")
update_book_parser.add_argument("book_pdf")



class BookAPI(Resource):
    @marshal_with(book_fields)
    def get(self ,book_id):
        book=Books.query.filter_by(book_id=book_id).first()
        if book:
            return book,200
        else:
            return NotFoundError(status_code=404)
        
    
   
    @marshal_with(book_fields)
    def put(self,book_id):
        args = update_book_parser.parse_args()
        book_name = args.get('book_name',None)
        book_content= args.get('book_content',None)
        book_author= args.get('book_author',None)
        book_image = args.get('book_image',None)
        book_pdf = args.get('book_pdf',None)
        
        book=Books.query.filter_by(book_id=book_id).first()
        
        if book_name:
            book.book_name = book_name
                
        if book_content:
            book.book_content = book_content
        if book_author :
            book.book_author = book_author
                    
        if book_image in request.files:
            book_image = request.files['book_image']
            if book_image:
                filename = secure_filename(book_image.filename)
                book_image_path = os.path.join(app.config['UPLOAD_FOLDER_IMAGES'], filename)
                book_image.save(book_image_path)
                book.book_image = book_image_path

        if book_pdf in request.files:
            book_pdf = request.files['book_pdf']
            if book_pdf:
                filename = secure_filename(book_pdf.filename)
                book_pdf_path = os.path.join(app.config['UPLOAD_FOLDER_FILES'], filename)
                book_pdf.save(book_pdf_path)
                book.book_pdf = book_pdf_path

        db.session.commit()
        return book, 200
        
            





    def delete(self,book_id):
        # if get_user_role=='librarian':
            books=Books.query.filter_by(book_id=book_id).first()
            if books:
                db.session.delete(books)
                db.session.commit()
                return 200,'successfully deleted'
            else:
                raise NotFoundError(status_code=404)

        # else:
        #     return NotAuthorizedError(status_code=403, error_message="Access Denied")
        

    
    @marshal_with(book_fields)
    
    def post(self,section_id):
        # if get_user_role=='librarian':
            args=create_book_parser.parse_args()
            book_name = args.get('book_name',None)
            book_content= args.get('book_content',None)
            book_author= args.get('book_author',None)
            book_image = args.get('book_image',None)
            book_pdf = args.get('book_pdf',None)

            
           

            if not 'book_name':
                return BusinessValidationError(400,'BBE001','Book name required')
            
            if not 'book_content' :
                return BusinessValidationError(400,'BBE003','Book content is required')
            if not 'book_author' :
                return BusinessValidationError(400,'BBE004','Book author is required')
            if not 'book_image':
                return BusinessValidationError(400,'BBE005','Book image is required')
            
            if not 'book_pdf' :
                return BusinessValidationError(400,'BBE007','Book files is required')
            section = Section.query.get(section_id)
            if not section:
                return NotFoundError(status_code=404, error_message='Section not found')
            try:
                book=Books(book_name=book_name,book_content=book_content,book_author=book_author,book_image=book_image,book_pdf=book_pdf,section_id=section_id)
                    
                db.session.add(book)
                db.session.commit()
                return book, 200
            except Exception as e:
                return {"error":str(e)},500

        # else:
        #     return NotAuthorizedError(status_code=403, error_message="Access Denied")
