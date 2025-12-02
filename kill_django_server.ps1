# PowerShell script to safely kill Django development servers on port 8000
# Usage: Run this script whenever you suspect zombie Django processes

Write-Host "Searching for processes on port 8000..." -ForegroundColor Cyan

# Find all processes using port 8000
$processIds = netstat -ano | findstr ":8000" | ForEach-Object {
    if ($_ -match '\s+(\d+)\s*$') {
        $matches[1]
    }
} | Select-Object -Unique | Where-Object { $_ -ne $null }

if ($processIds.Count -eq 0) {
    Write-Host "No processes found on port 8000. Port is free!" -ForegroundColor Green
    exit 0
}

Write-Host "Found the following PIDs on port 8000: $($processIds -join ', ')" -ForegroundColor Yellow

foreach ($pid in $processIds) {
    try {
        # Get process name before killing
        $processName = (Get-Process -Id $pid -ErrorAction SilentlyContinue).ProcessName
        
        Write-Host "Killing PID $pid ($processName)..." -ForegroundColor Yellow
        taskkill /PID $pid /F 2>&1 | Out-Null
        
        Write-Host "Successfully killed PID $pid" -ForegroundColor Green
    }
    catch {
        Write-Host "Failed to kill PID $pid : $_" -ForegroundColor Red
    }
}

Write-Host "`nVerifying port 8000 is now free..." -ForegroundColor Cyan
Start-Sleep -Seconds 1

$stillRunning = netstat -ano | findstr ":8000"
if ($stillRunning) {
    Write-Host "Warning: Some processes may still be running on port 8000:" -ForegroundColor Red
    Write-Host $stillRunning
} else {
    Write-Host "Port 8000 is now completely free!" -ForegroundColor Green
}
