from app import db
from flask_login import UserMixin
from datetime import datetime

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    profiles = db.relationship('Profile', backref='user', lazy=True)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    budget = db.Column(db.String(50), nullable=False)
    risk_appetite = db.Column(db.String(50), nullable=False)
    time_horizon = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    stock_preferences = db.relationship('StockPreference', backref='profile', lazy=True)
    sector_preferences = db.relationship('SectorPreference', backref='profile', lazy=True)
    learning_preferences = db.relationship('LearningPreference', backref='profile', lazy=True)
    
    def __repr__(self):
        return f'<Profile {self.id} for User {self.user_id}>'

class StockPreference(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profile.id'), nullable=False)
    stock_type = db.Column(db.String(50), nullable=False)
    
    def __repr__(self):
        return f'<StockPreference {self.stock_type}>'

class SectorPreference(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profile.id'), nullable=False)
    sector = db.Column(db.String(50), nullable=False)
    
    def __repr__(self):
        return f'<SectorPreference {self.sector}>'

class LearningPreference(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('profile.id'), nullable=False)
    knowledge_level = db.Column(db.String(50), nullable=False)
    mode = db.Column(db.String(50), nullable=False)
    topic = db.Column(db.String(50), nullable=False)
    
    def __repr__(self):
        return f'<LearningPreference {self.topic}>'
