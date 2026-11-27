"""
Database models and operations for the Truck Analysis application.
Replaces config.json and events.json with SQLite database.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
import json

db = SQLAlchemy()

# --- Configuration Model ---
class Config(db.Model):
    """Stores application configuration settings"""
    __tablename__ = 'config'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False, index=True)
    value = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f'<Config {self.key}>'

# --- User Model ---
class User(db.Model):
    """Stores user information"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    role = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f'<User {self.name} - {self.role}>'
    
    def to_dict(self):
        return {
            'name': self.name,
            'role': self.role
        }

# --- Truck Model ---
class Truck(db.Model):
    """Stores truck information"""
    __tablename__ = 'trucks'
    
    id = db.Column(db.Integer, primary_key=True)
    truck_id = db.Column(db.String(50), unique=True, nullable=False, index=True)
    license_plate = db.Column(db.String(50))
    driver_name = db.Column(db.String(100))
    bay = db.Column(db.String(50))
    status = db.Column(db.String(50), default='Active')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationship to events
    events = db.relationship('Event', backref='truck', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Truck {self.truck_id}>'
    
    def to_dict(self, include_events=True):
        result = {
            'id': self.truck_id,
            'license_plate': self.license_plate,
            'driver_name': self.driver_name,
            'bay': self.bay,
            'status': self.status
        }
        if include_events:
            result['events'] = {}
            for event in self.events:
                result['events'][event.event_name] = event.timestamp.isoformat()
            # Add gate_in if exists
            for event in self.events:
                if event.event_name == "Truck Arrived at Facility":
                    result['gate_in'] = event.timestamp.isoformat()
                    break
        return result

# --- Event Model ---
class Event(db.Model):
    """Stores event information for trucks"""
    __tablename__ = 'events'
    
    id = db.Column(db.Integer, primary_key=True)
    truck_db_id = db.Column(db.Integer, db.ForeignKey('trucks.id'), nullable=False, index=True)
    event_name = db.Column(db.String(200), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f'<Event {self.event_name} for Truck ID {self.truck_db_id}>'
    
    def to_dict(self):
        truck = Truck.query.get(self.truck_db_id)
        return {
            'event_name': self.event_name,
            'timestamp': self.timestamp.isoformat(),
            'truck_id': truck.truck_id if truck else None,
            'truck_data': {
                'id': truck.truck_id,
                'license_plate': truck.license_plate,
                'driver_name': truck.driver_name,
                'bay': truck.bay
            } if truck else None
        }


# --- Database Helper Functions ---

def init_db(app):
    """Initialize the database with the Flask app"""
    db.init_app(app)
    with app.app_context():
        db.create_all()
        # Initialize default configuration if empty
        if Config.query.count() == 0:
            init_default_config()

def init_default_config():
    """Initialize default configuration values"""
    default_config = {
        'sla_threshold': 45,
        'idle_alert_threshold': 10,
        'cost_per_idle_minute': 2.5,
        'camera_url_1': '',
        'gate_rfid_url': ''
    }
    
    for key, value in default_config.items():
        config_entry = Config(key=key, value=str(value))
        db.session.add(config_entry)
    
    # Add default admin user if no users exist
    if User.query.count() == 0:
        admin_user = User(name='admin', role='Admin')
        db.session.add(admin_user)
    
    db.session.commit()

def get_config():
    """Get all configuration as a dictionary"""
    config_dict = {}
    
    # Get all config entries
    configs = Config.query.all()
    for config in configs:
        key = config.key
        value = config.value
        
        # Try to convert to appropriate type
        try:
            if value.lower() in ('true', 'false'):
                value = value.lower() == 'true'
            elif '.' in value:
                value = float(value)
            else:
                value = int(value)
        except (ValueError, AttributeError):
            pass  # Keep as string
        
        config_dict[key] = value
    
    # Add users list
    users = User.query.all()
    config_dict['users'] = [user.to_dict() for user in users]
    
    return config_dict

def save_config(config_data):
    """Save configuration to database"""
    try:
        # Update configuration values
        for key, value in config_data.items():
            if key == 'users':
                continue  # Users are handled separately
            
            config_entry = Config.query.filter_by(key=key).first()
            if config_entry:
                config_entry.value = str(value)
                config_entry.updated_at = datetime.now(timezone.utc)
            else:
                config_entry = Config(key=key, value=str(value))
                db.session.add(config_entry)
        
        # Handle users if provided
        if 'users' in config_data:
            # Don't delete users, they should be managed separately
            pass
        
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f"Error saving config: {e}")
        return False

def add_user(name, role):
    """Add a new user"""
    try:
        # Check if user already exists
        existing_user = User.query.filter_by(name=name).first()
        if existing_user:
            return False, "User already exists"
        
        new_user = User(name=name, role=role)
        db.session.add(new_user)
        db.session.commit()
        return True, "User added successfully"
    except Exception as e:
        db.session.rollback()
        print(f"Error adding user: {e}")
        return False, str(e)

def remove_user(name):
    """Remove a user by name"""
    try:
        user = User.query.filter_by(name=name).first()
        if user:
            db.session.delete(user)
            db.session.commit()
            return True, "User removed successfully"
        return False, "User not found"
    except Exception as e:
        db.session.rollback()
        print(f"Error removing user: {e}")
        return False, str(e)

def add_or_update_truck(truck_id, license_plate=None, driver_name=None, bay=None, status='Active'):
    """Add or update truck information"""
    try:
        truck = Truck.query.filter_by(truck_id=truck_id).first()
        if truck:
            # Update existing truck
            if license_plate: truck.license_plate = license_plate
            if driver_name: truck.driver_name = driver_name
            if bay: truck.bay = bay
            if status: truck.status = status
        else:
            # Create new truck
            truck = Truck(
                truck_id=truck_id,
                license_plate=license_plate,
                driver_name=driver_name,
                bay=bay,
                status=status
            )
            db.session.add(truck)
        
        db.session.commit()
        return truck
    except Exception as e:
        db.session.rollback()
        print(f"Error adding/updating truck: {e}")
        return None

def add_event(truck_id, event_name, timestamp_str=None):
    """Add a new event for a truck"""
    try:
        # Get or create truck
        truck = Truck.query.filter_by(truck_id=truck_id).first()
        if not truck:
            truck = add_or_update_truck(truck_id)
        
        if not truck:
            return False
        
        # Parse timestamp
        if timestamp_str:
            try:
                if isinstance(timestamp_str, str):
                    timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                else:
                    timestamp = timestamp_str
            except:
                timestamp = datetime.now(timezone.utc)
        else:
            timestamp = datetime.now(timezone.utc)
        
        # Create event
        event = Event(
            truck_db_id=truck.id,
            event_name=event_name,
            timestamp=timestamp
        )
        db.session.add(event)
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f"Error adding event: {e}")
        return False

def get_all_trucks_with_events():
    """Get all trucks with their events"""
    trucks = Truck.query.all()
    result = {}
    for truck in trucks:
        result[truck.truck_id] = truck.to_dict(include_events=True)
    return result

def get_all_events():
    """Get all events across all trucks"""
    events = Event.query.order_by(Event.timestamp).all()
    return [event.to_dict() for event in events]

def clear_all_events():
    """Clear all events from the database (useful for testing)"""
    try:
        Event.query.delete()
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f"Error clearing events: {e}")
        return False

def clear_all_trucks():
    """Clear all trucks from the database (useful for testing)"""
    try:
        Truck.query.delete()
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f"Error clearing trucks: {e}")
        return False
