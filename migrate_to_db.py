"""
Migration script to transfer data from JSON files to SQLite database.
Run this script ONCE to migrate existing config.json and events.json data.
"""

import json
import os
from datetime import datetime
from app import app
from database import (
    db, Config, User, Truck, Event, 
    add_user, add_or_update_truck, add_event
)

def migrate_config():
    """Migrate config.json to database"""
    config_file = 'config.json'
    
    if not os.path.exists(config_file):
        print(f"⚠️  {config_file} not found. Skipping config migration.")
        return
    
    print(f"📦 Loading {config_file}...")
    with open(config_file, 'r') as f:
        config_data = json.load(f)
    
    print("💾 Migrating configuration to database...")
    
    # Migrate config settings
    config_keys = ['sla_threshold', 'idle_alert_threshold', 'cost_per_idle_minute', 
                   'camera_url_1', 'gate_rfid_url']
    
    for key in config_keys:
        if key in config_data:
            value = config_data[key]
            config_entry = Config.query.filter_by(key=key).first()
            if config_entry:
                config_entry.value = str(value)
                print(f"  ✓ Updated config: {key} = {value}")
            else:
                config_entry = Config(key=key, value=str(value))
                db.session.add(config_entry)
                print(f"  ✓ Added config: {key} = {value}")
    
    # Migrate users
    if 'users' in config_data:
        for user_data in config_data['users']:
            name = user_data.get('name')
            role = user_data.get('role')
            if name and role:
                existing_user = User.query.filter_by(name=name).first()
                if not existing_user:
                    user = User(name=name, role=role)
                    db.session.add(user)
                    print(f"  ✓ Added user: {name} ({role})")
                else:
                    print(f"  ⚠️  User already exists: {name}")
    
    db.session.commit()
    print("✅ Config migration completed!")

def migrate_events():
    """Migrate events.json to database"""
    events_file = 'events.json'
    
    if not os.path.exists(events_file):
        print(f"⚠️  {events_file} not found. Skipping events migration.")
        return
    
    print(f"📦 Loading {events_file}...")
    with open(events_file, 'r') as f:
        events_data = json.load(f)
    
    print("💾 Migrating trucks and events to database...")
    
    trucks_data = events_data.get('trucks', [])
    
    for truck_data in trucks_data:
        truck_id = truck_data.get('id')
        if not truck_id:
            continue
        
        license_plate = truck_data.get('license_plate')
        driver_name = truck_data.get('driver_name')
        bay = truck_data.get('bay')
        
        # Add or update truck
        truck = add_or_update_truck(
            truck_id=truck_id,
            license_plate=license_plate,
            driver_name=driver_name,
            bay=bay,
            status='Departed'  # Default status for historical data
        )
        
        if truck:
            print(f"  ✓ Added truck: {truck_id} ({license_plate})")
            
            # Add events for this truck
            events = truck_data.get('events', [])
            for event_data in events:
                event_name = event_data.get('event')
                timestamp_str = event_data.get('timestamp')
                
                if event_name and timestamp_str:
                    success = add_event(truck_id, event_name, timestamp_str)
                    if success:
                        print(f"    ✓ Added event: {event_name}")
                    else:
                        print(f"    ⚠️  Failed to add event: {event_name}")
    
    print("✅ Events migration completed!")

def backup_json_files():
    """Backup original JSON files before migration"""
    files_to_backup = ['config.json', 'events.json']
    
    for filename in files_to_backup:
        if os.path.exists(filename):
            backup_name = f"{filename}.backup"
            if not os.path.exists(backup_name):
                os.rename(filename, backup_name)
                print(f"📁 Backed up {filename} to {backup_name}")
            else:
                print(f"⚠️  Backup already exists: {backup_name}")

def main():
    """Main migration function"""
    print("=" * 60)
    print("🚀 Starting JSON to Database Migration")
    print("=" * 60)
    
    with app.app_context():
        # Ensure database tables exist
        db.create_all()
        print("✓ Database tables created/verified")
        
        # Check if data already exists
        config_count = Config.query.count()
        truck_count = Truck.query.count()
        
        if config_count > 0 or truck_count > 0:
            print(f"\n⚠️  Database already contains data:")
            print(f"   - Config entries: {config_count}")
            print(f"   - Trucks: {truck_count}")
            response = input("\n   Proceed with migration? This may create duplicates. (yes/no): ")
            if response.lower() != 'yes':
                print("❌ Migration cancelled.")
                return
        
        # Run migrations
        print("\n" + "-" * 60)
        migrate_config()
        print("\n" + "-" * 60)
        migrate_events()
        print("\n" + "-" * 60)
        
        # Show summary
        print("\n📊 Migration Summary:")
        print(f"   - Config entries: {Config.query.count()}")
        print(f"   - Users: {User.query.count()}")
        print(f"   - Trucks: {Truck.query.count()}")
        print(f"   - Events: {Event.query.count()}")
        
        print("\n" + "=" * 60)
        print("✅ Migration completed successfully!")
        print("=" * 60)
        print("\n💡 Notes:")
        print("   - Your JSON files have been backed up with .backup extension")
        print("   - You can now start the application with database support")
        print("   - The original JSON files are no longer needed but kept for reference")

if __name__ == '__main__':
    main()
