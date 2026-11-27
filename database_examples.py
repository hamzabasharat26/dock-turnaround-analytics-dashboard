"""
Quick Reference: Common Database Operations

This file provides code examples for common database operations
you might need when extending or maintaining the application.
"""

from app import app
from database import (
    db, Config, User, Truck, Event,
    get_config, save_config, add_user, remove_user,
    add_or_update_truck, add_event, get_all_trucks_with_events, get_all_events
)

# ============================================
# CONFIGURATION OPERATIONS
# ============================================

def example_get_config():
    """Get all configuration settings"""
    with app.app_context():
        config = get_config()
        print("Current Configuration:")
        for key, value in config.items():
            print(f"  {key}: {value}")

def example_update_config():
    """Update configuration settings"""
    with app.app_context():
        config = get_config()
        config['sla_threshold'] = 50
        config['camera_url_1'] = 'rtsp://new.camera.url/stream'
        save_config(config)
        print("Configuration updated!")

def example_add_config_key():
    """Add a new configuration key"""
    with app.app_context():
        new_config = Config(key='new_feature_enabled', value='true')
        db.session.add(new_config)
        db.session.commit()
        print("New config key added!")

# ============================================
# USER OPERATIONS
# ============================================

def example_add_user():
    """Add a new user"""
    with app.app_context():
        success, message = add_user('john.doe@example.com', 'Supervisor')
        print(message)

def example_remove_user():
    """Remove a user"""
    with app.app_context():
        success, message = remove_user('john.doe@example.com')
        print(message)

def example_list_users():
    """List all users"""
    with app.app_context():
        users = User.query.all()
        print("All Users:")
        for user in users:
            print(f"  - {user.name} ({user.role})")

def example_update_user_role():
    """Update a user's role"""
    with app.app_context():
        user = User.query.filter_by(name='john.doe@example.com').first()
        if user:
            user.role = 'Executive'
            db.session.commit()
            print(f"Updated {user.name} to {user.role}")
        else:
            print("User not found")

# ============================================
# TRUCK OPERATIONS
# ============================================

def example_add_truck():
    """Add or update a truck"""
    with app.app_context():
        truck = add_or_update_truck(
            truck_id='truck_002',
            license_plate='XY 1234',
            driver_name='Jane Smith',
            bay='Bay 2',
            status='Active'
        )
        print(f"Truck added: {truck.truck_id}")

def example_list_trucks():
    """List all trucks"""
    with app.app_context():
        trucks = Truck.query.all()
        print("All Trucks:")
        for truck in trucks:
            print(f"  - {truck.truck_id} ({truck.license_plate}) - {truck.bay}")

def example_get_truck_with_events():
    """Get a specific truck with all its events"""
    with app.app_context():
        truck = Truck.query.filter_by(truck_id='truck_001').first()
        if truck:
            print(f"Truck: {truck.truck_id}")
            print(f"Events: {len(truck.events)}")
            for event in truck.events:
                print(f"  - {event.event_name} at {event.timestamp}")

def example_update_truck_status():
    """Update truck status"""
    with app.app_context():
        truck = Truck.query.filter_by(truck_id='truck_001').first()
        if truck:
            truck.status = 'Departed'
            db.session.commit()
            print(f"Truck {truck.truck_id} status updated to {truck.status}")

# ============================================
# EVENT OPERATIONS
# ============================================

def example_add_event():
    """Add a new event"""
    with app.app_context():
        success = add_event(
            truck_id='truck_001',
            event_name='Truck Arrived at Gate',
            timestamp_str='2025-12-31T10:00:00Z'
        )
        if success:
            print("Event added successfully!")

def example_list_events_for_truck():
    """List all events for a specific truck"""
    with app.app_context():
        truck = Truck.query.filter_by(truck_id='truck_001').first()
        if truck:
            events = Event.query.filter_by(truck_db_id=truck.id).order_by(Event.timestamp).all()
            print(f"Events for {truck.truck_id}:")
            for event in events:
                print(f"  - {event.timestamp}: {event.event_name}")

def example_count_events():
    """Count total events in database"""
    with app.app_context():
        total_events = Event.query.count()
        print(f"Total events in database: {total_events}")

def example_get_recent_events():
    """Get the most recent events"""
    with app.app_context():
        recent_events = Event.query.order_by(Event.timestamp.desc()).limit(10).all()
        print("Recent 10 events:")
        for event in recent_events:
            truck = Truck.query.get(event.truck_db_id)
            print(f"  - {event.timestamp}: {event.event_name} ({truck.truck_id if truck else 'Unknown'})")

def example_search_events():
    """Search for events by name"""
    with app.app_context():
        search_term = "Truck Arrived"
        events = Event.query.filter(Event.event_name.contains(search_term)).all()
        print(f"Events containing '{search_term}':")
        for event in events:
            print(f"  - {event.event_name} at {event.timestamp}")

# ============================================
# COMPLEX QUERIES
# ============================================

def example_trucks_with_event_count():
    """Get trucks with their event counts"""
    with app.app_context():
        from sqlalchemy import func
        
        results = db.session.query(
            Truck.truck_id,
            Truck.license_plate,
            func.count(Event.id).label('event_count')
        ).outerjoin(Event, Truck.id == Event.truck_db_id
        ).group_by(Truck.id).all()
        
        print("Trucks with event counts:")
        for truck_id, plate, count in results:
            print(f"  - {truck_id} ({plate}): {count} events")

def example_events_by_date():
    """Get events grouped by date"""
    with app.app_context():
        from sqlalchemy import func
        
        results = db.session.query(
            func.date(Event.timestamp).label('date'),
            func.count(Event.id).label('event_count')
        ).group_by(func.date(Event.timestamp)).all()
        
        print("Events by date:")
        for date, count in results:
            print(f"  - {date}: {count} events")

def example_get_trucks_by_status():
    """Get trucks filtered by status"""
    with app.app_context():
        active_trucks = Truck.query.filter_by(status='Active').all()
        print(f"Active trucks: {len(active_trucks)}")
        for truck in active_trucks:
            print(f"  - {truck.truck_id} in {truck.bay}")

# ============================================
# DATA MANAGEMENT
# ============================================

def example_backup_database():
    """Create a backup of the database"""
    import shutil
    from datetime import datetime
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f'truck_analysis_backup_{timestamp}.db'
    shutil.copy('truck_analysis.db', backup_file)
    print(f"Database backed up to {backup_file}")

def example_clear_old_events():
    """Clear events older than a certain date"""
    with app.app_context():
        from datetime import timedelta
        
        cutoff_date = datetime.now() - timedelta(days=30)
        old_events = Event.query.filter(Event.timestamp < cutoff_date).all()
        
        print(f"Found {len(old_events)} events older than 30 days")
        # Uncomment to actually delete
        # for event in old_events:
        #     db.session.delete(event)
        # db.session.commit()
        # print("Old events deleted")

def example_export_to_json():
    """Export database data to JSON format"""
    import json
    
    with app.app_context():
        trucks_data = get_all_trucks_with_events()
        
        with open('export_data.json', 'w') as f:
            json.dump({'trucks': list(trucks_data.values())}, f, indent=2)
        
        print("Data exported to export_data.json")

# ============================================
# MAINTENANCE
# ============================================

def example_vacuum_database():
    """Optimize database (reclaim space)"""
    with app.app_context():
        db.session.execute('VACUUM')
        print("Database optimized")

def example_check_database_size():
    """Check database file size"""
    import os
    
    if os.path.exists('truck_analysis.db'):
        size_bytes = os.path.getsize('truck_analysis.db')
        size_mb = size_bytes / (1024 * 1024)
        print(f"Database size: {size_mb:.2f} MB")
    else:
        print("Database file not found")

# ============================================
# MAIN MENU
# ============================================

if __name__ == '__main__':
    print("=" * 60)
    print("Database Operations Quick Reference")
    print("=" * 60)
    print("\nAvailable examples:")
    print("1. Configuration operations")
    print("2. User management")
    print("3. Truck operations")
    print("4. Event operations")
    print("5. Complex queries")
    print("6. Data management")
    print("\nUncomment the function calls below to try them out:")
    print()
    
    # Uncomment any of these to run examples:
    # example_get_config()
    # example_list_users()
    # example_list_trucks()
    # example_count_events()
    # example_check_database_size()
    
    print("Refer to the function definitions above for more examples.")
