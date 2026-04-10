import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'hclv-careernet-secure-key')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///hclv.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = 'static/uploads'