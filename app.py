from datetime import timedelta
from flask_restful import Api
from flask import Flask
from application.config import *
from application.database import db
from flask_cors import CORS
from flask_jwt_extended import JWTManager


app=None
api=None

def create_app(UPLOAD_FOLDER_IMAGES,UPLOAD_FOLDER_FILES, DB):
    app = Flask(__name__,template_folder="templates")
    CORS(app)
    app.secret_key='Soemedkjjt4ewrdcxx'
    app.config['SQLALCHEMY_DATABASE_URI'] = DB
    app.config['UPLOAD_FOLDER_IMAGES'] = UPLOAD_FOLDER_FILES
    app.config['UPLOAD_FOLDER_FILES'] = UPLOAD_FOLDER_IMAGES
    app.config['JWT_SECRET_KEY'] = 'JWtSecrteKEy232'
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
    app.config['CORS_HEADERS']= 'Content-Type '
    
    db.init_app(app)
    api=Api(app)
    app.app_context().push()
    

    return app,api
app,api= create_app(UPLOAD_FOLDER_IMAGES,UPLOAD_FOLDER_FILES, DB)

jwt=JWTManager(app)



# from application.api import User_signup,UserLogin,SectionAPI,BookAPI
# api.add_resource(User_signup,'/api/user')
# api.add_resource(UserLogin,'/api/user/login')
# api.add_resource(SectionAPI,"/api/section","/api/section/<int:section_id>")
# api.add_resource(BookAPI,'/api/book/<int:book_id>','/api/<int:section_id>/book')

from application.controllers import *

if __name__=='__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
