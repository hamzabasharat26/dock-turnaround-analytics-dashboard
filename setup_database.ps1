# Database Setup and Migration Script
# Run this script to set up the database for the first time

Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  Truck Analysis System - Database Setup" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check if virtual environment exists
Write-Host "[Step 1/4] Checking Python environment..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    Write-Host "  Virtual environment not found. Creating..." -ForegroundColor White
    python -m venv venv
    Write-Host "  ✓ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "  ✓ Virtual environment found" -ForegroundColor Green
}

# Step 2: Activate virtual environment and install dependencies
Write-Host ""
Write-Host "[Step 2/4] Installing dependencies..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"
pip install -r requirements.txt --quiet
Write-Host "  ✓ Dependencies installed" -ForegroundColor Green

# Step 3: Check if migration is needed
Write-Host ""
Write-Host "[Step 3/4] Checking for existing data..." -ForegroundColor Yellow

$configExists = Test-Path "config.json"
$eventsExists = Test-Path "events.json"
$dbExists = Test-Path "truck_analysis.db"

if ($dbExists) {
    Write-Host "  ✓ Database already exists" -ForegroundColor Green
    Write-Host "  ℹ Migration not needed" -ForegroundColor Cyan
} elseif ($configExists -or $eventsExists) {
    Write-Host "  ℹ JSON files found. Migration needed." -ForegroundColor Yellow
    Write-Host ""
    $response = Read-Host "  Do you want to migrate JSON data to database? (Y/N)"
    if ($response -eq "Y" -or $response -eq "y") {
        Write-Host ""
        Write-Host "[Running Migration...]" -ForegroundColor Yellow
        python migrate_to_db.py
    } else {
        Write-Host "  ⚠ Skipped migration. Database will be initialized with defaults." -ForegroundColor Yellow
    }
} else {
    Write-Host "  ℹ No existing data found. Database will be initialized with defaults." -ForegroundColor Cyan
}

# Step 4: Summary
Write-Host ""
Write-Host "[Step 4/4] Setup Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  Setup Summary" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  ✓ Dependencies installed" -ForegroundColor Green
Write-Host "  ✓ Database configured" -ForegroundColor Green
Write-Host ""
Write-Host "  To start the application, run:" -ForegroundColor White
Write-Host "    python app.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Default login credentials:" -ForegroundColor White
Write-Host "    Username: admin" -ForegroundColor Cyan
Write-Host "    Password: 123" -ForegroundColor Cyan
Write-Host ""
Write-Host "=====================================================" -ForegroundColor Cyan
