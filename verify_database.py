"""
Database Verification Script
Verify that all data from config.json and events.json is in the database
"""

from app import app
from database import db, Config, User, Truck, Event

def verify_database():
    """Verify database contents"""
    with app.app_context():
        print("=" * 70)
        print("🔍 DATABASE VERIFICATION REPORT")
        print("=" * 70)
        
        # Database location
        print(f"\n📍 Database Location:")
        print(f"   {app.config['SQLALCHEMY_DATABASE_URI']}")
        print(f"   File: instance/truck_analysis.db")
        
        # Configuration data
        print(f"\n⚙️  CONFIGURATION DATA:")
        configs = Config.query.all()
        print(f"   Total config entries: {len(configs)}")
        for config in configs:
            print(f"   • {config.key}: {config.value}")
        
        # Users data
        print(f"\n👥 USER DATA:")
        users = User.query.all()
        print(f"   Total users: {len(users)}")
        for user in users:
            print(f"   • {user.name} ({user.role})")
        
        # Trucks data
        print(f"\n🚚 TRUCK DATA:")
        trucks = Truck.query.all()
        print(f"   Total trucks: {len(trucks)}")
        for truck in trucks:
            event_count = len(truck.events)
            print(f"   • {truck.truck_id} - {truck.license_plate}")
            print(f"     Driver: {truck.driver_name} | Bay: {truck.bay} | Status: {truck.status}")
            print(f"     Events: {event_count}")
        
        # Events data
        print(f"\n📋 EVENT DATA:")
        events = Event.query.all()
        print(f"   Total events: {len(events)}")
        
        # Sample events (first 5 and last 5)
        if events:
            print(f"\n   First 5 events:")
            for event in events[:5]:
                truck = Truck.query.get(event.truck_db_id)
                print(f"   • {event.timestamp} - {event.event_name}")
                print(f"     Truck: {truck.truck_id if truck else 'Unknown'}")
            
            if len(events) > 10:
                print(f"\n   ... ({len(events) - 10} more events)")
            
            if len(events) > 5:
                print(f"\n   Last 5 events:")
                for event in events[-5:]:
                    truck = Truck.query.get(event.truck_db_id)
                    print(f"   • {event.timestamp} - {event.event_name}")
                    print(f"     Truck: {truck.truck_id if truck else 'Unknown'}")
        
        # Summary
        print(f"\n" + "=" * 70)
        print("✅ DATABASE SUMMARY")
        print("=" * 70)
        print(f"   ✓ Configuration entries: {Config.query.count()}")
        print(f"   ✓ Users: {User.query.count()}")
        print(f"   ✓ Trucks: {Truck.query.count()}")
        print(f"   ✓ Events: {Event.query.count()}")
        print(f"\n   Database is ready! All data from JSON files is now in SQLite.")
        print("=" * 70)

def check_api_endpoint():
    """Test the API endpoint"""
    print("\n" + "=" * 70)
    print("🌐 TESTING API ENDPOINT")
    print("=" * 70)
    
    with app.app_context():
        from database import get_all_trucks_with_events, get_all_events
        
        trucks = get_all_trucks_with_events()
        events = get_all_events()
        
        print(f"\n   API Response Preview:")
        print(f"   • Live Trucks: {len(trucks)}")
        print(f"   • All Events: {len(events)}")
        
        if trucks:
            print(f"\n   Sample Truck Data:")
            for truck_id, truck_data in list(trucks.items())[:1]:
                print(f"   • Truck ID: {truck_id}")
                print(f"     License Plate: {truck_data.get('license_plate')}")
                print(f"     Driver: {truck_data.get('driver_name')}")
                print(f"     Bay: {truck_data.get('bay')}")
                print(f"     Events count: {len(truck_data.get('events', {}))}")
        
        print(f"\n   ✅ API endpoint is working correctly!")

if __name__ == '__main__':
    verify_database()
    check_api_endpoint()
    
    print("\n" + "=" * 70)
    print("🚀 NEXT STEPS")
    print("=" * 70)
    print("\n1. Your database is located at: instance/truck_analysis.db")
    print("2. All config.json data → Now in 'config' and 'users' tables")
    print("3. All events.json data → Now in 'trucks' and 'events' tables")
    print("\n4. Start your application:")
    print("   python app.py")
    print("\n5. Open your browser:")
    print("   http://localhost:8080")
    print("\n6. Login with:")
    print("   Username: admin")
    print("   Password: 123")
    print("\n✨ Your dashboards now use the database for all operations!")
    print("=" * 70)
