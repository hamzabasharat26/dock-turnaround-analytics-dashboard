# Database Migration Guide

## Overview
This project has been successfully migrated from JSON file storage (config.json and events.json) to a SQLite database backend. All functionality remains the same, but data is now stored persistently in a database.

## What Changed

### Before (JSON Files)
- **config.json**: Stored application settings and user information
- **events.json**: Stored truck and event data

### After (Database)
- **truck_analysis.db**: SQLite database containing all data
- **database.py**: Database models and helper functions
- Tables: `config`, `users`, `trucks`, `events`

## Benefits of Database Migration
✅ **Better Performance**: Faster queries and data retrieval  
✅ **Data Integrity**: ACID compliance and transactional support  
✅ **Scalability**: Easy to add new features and relationships  
✅ **Concurrent Access**: Multiple users can access safely  
✅ **Query Power**: Complex queries and filtering capabilities  
✅ **Data Relationships**: Proper foreign key constraints  

## Installation Steps

### 1. Install New Dependencies
```bash
pip install -r requirements.txt
```
This will install Flask-SQLAlchemy in addition to existing dependencies.

### 2. Run Migration Script (One-time only)
If you have existing data in config.json or events.json:
```bash
python migrate_to_db.py
```

This script will:
- Create the database schema
- Migrate all configuration settings
- Migrate all user accounts
- Migrate all truck and event data
- Backup your original JSON files as `.backup`

### 3. Start the Application
```bash
python app.py
```

The application will automatically:
- Initialize the database on first run
- Create default configuration if none exists
- Create a default admin user if needed

## Database Schema

### Tables

#### 1. **config**
Stores application configuration settings
- `id`: Primary key
- `key`: Setting name (unique)
- `value`: Setting value (stored as text)
- `updated_at`: Last update timestamp

#### 2. **users**
Stores user accounts
- `id`: Primary key
- `name`: Username (unique)
- `role`: User role (Admin, Supervisor, Executive)
- `created_at`: Account creation timestamp

#### 3. **trucks**
Stores truck information
- `id`: Primary key (internal)
- `truck_id`: Truck identifier (unique)
- `license_plate`: License plate number
- `driver_name`: Driver's name
- `bay`: Bay assignment
- `status`: Current status (Active, Departed, etc.)
- `created_at`: Record creation timestamp

#### 4. **events**
Stores events for each truck
- `id`: Primary key
- `truck_db_id`: Foreign key to trucks table
- `event_name`: Name of the event
- `timestamp`: When the event occurred
- `created_at`: Record creation timestamp

## API Changes

### No Breaking Changes!
All existing routes and endpoints work exactly the same way. The only difference is where the data is stored.

### Internal Changes
- `load_config()` → Fetches from database
- `save_config()` → Saves to database
- `/api/static_data` → Queries database
- User management → Database operations
- Event logging → Database inserts

## Backwards Compatibility

Your original JSON files are:
- **Preserved** as `.backup` files after migration
- **No longer used** by the application
- **Safe to delete** after verifying the migration worked correctly

## Database Management

### View Database Contents
You can use any SQLite browser to inspect the database:
- [DB Browser for SQLite](https://sqlitebrowser.org/) (Recommended)
- [SQLite Viewer (VS Code Extension)](https://marketplace.visualstudio.com/items?itemName=qwtel.sqlite-viewer)
- Command line: `sqlite3 truck_analysis.db`

### Backup Database
Simply copy the database file:
```bash
copy truck_analysis.db truck_analysis.db.backup
```

### Reset Database
Delete the database file and restart the application:
```bash
del truck_analysis.db
python app.py
```

## Troubleshooting

### Problem: "No module named 'database'"
**Solution**: Make sure `database.py` is in the same directory as `app.py`

### Problem: "No such table: config"
**Solution**: Delete `truck_analysis.db` and restart the app to recreate tables

### Problem: "Database is locked"
**Solution**: Make sure only one instance of the app is running

### Problem: Migration fails with duplicate errors
**Solution**: This means data already exists in the database. You can either:
- Delete the database file and run migration again
- Skip migration if data is already migrated

## Developer Notes

### Adding New Configuration Options
```python
from database import Config, db

# Add new config entry
config = Config(key='new_setting', value='default_value')
db.session.add(config)
db.session.commit()
```

### Querying Events
```python
from database import Event, Truck

# Get all events for a specific truck
truck = Truck.query.filter_by(truck_id='truck_001').first()
events = truck.events  # Access via relationship

# Or query directly
events = Event.query.filter_by(truck_db_id=truck.id).all()
```

### Adding Custom Queries
Add new helper functions to `database.py` for complex operations.

## Performance Tips

1. **Indexes**: The database includes indexes on frequently queried columns
2. **Relationships**: Use SQLAlchemy relationships for efficient joins
3. **Batch Operations**: Use `db.session.add_all()` for bulk inserts
4. **Connection Pooling**: Already configured via Flask-SQLAlchemy

## Support

If you encounter any issues:
1. Check the console output for error messages
2. Verify database file permissions
3. Ensure all dependencies are installed
4. Check that port 8080 is available

## Summary

✨ **The migration is complete!** Your application now uses a proper database backend while maintaining all existing functionality. The flow, UI, and user experience remain identical - only the underlying storage mechanism has changed.

For questions or issues, refer to the Flask-SQLAlchemy documentation: https://flask-sqlalchemy.palletsprojects.com/
