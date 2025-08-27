# Create Desktop Shortcut for AI-Powered SaaS Application
# Run this script as Administrator to create shortcuts

param(
    [switch]$AllUsers # Create shortcut for all users
)

# Get desktop path
if ($AllUsers) {
    $DesktopPath = [Environment]::GetFolderPath("CommonDesktopDirectory")
    Write-Host "Creating shortcut for all users..." -ForegroundColor Yellow
} else {
    $DesktopPath = [Environment]::GetFolderPath("Desktop")
    Write-Host "Creating shortcut for current user..." -ForegroundColor Green
}

$ProjectPath = "E:\Jeans"
$ShortcutPath = Join-Path $DesktopPath "AI-Powered SaaS.lnk"

# Create shortcut
try {
    $WScriptShell = New-Object -ComObject WScript.Shell
    $Shortcut = $WScriptShell.CreateShortcut($ShortcutPath)
    
    # Set shortcut properties
    $Shortcut.TargetPath = "powershell.exe"
    $Shortcut.Arguments = "-ExecutionPolicy Bypass -File `"$ProjectPath\start_saas.ps1`""
    $Shortcut.WorkingDirectory = $ProjectPath
    $Shortcut.Description = "Launch AI-Powered Project Management SaaS Application"
    $Shortcut.WindowStyle = 1 # Normal window
    
    # Try to set a custom icon (using PowerShell icon as fallback)
    $IconPath = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
    if (Test-Path $IconPath) {
        $Shortcut.IconLocation = "$IconPath,0"
    }
    
    # Save the shortcut
    $Shortcut.Save()
    
    Write-Host "✅ Desktop shortcut created successfully!" -ForegroundColor Green
    Write-Host "📍 Location: $ShortcutPath" -ForegroundColor Cyan
    Write-Host "🚀 Double-click the shortcut to launch your SaaS application" -ForegroundColor Yellow
    
} catch {
    Write-Host "❌ Error creating desktop shortcut: $_" -ForegroundColor Red
    exit 1
}

# Create Start Menu shortcut as well
try {
    if ($AllUsers) {
        $StartMenuPath = [Environment]::GetFolderPath("CommonPrograms")
    } else {
        $StartMenuPath = [Environment]::GetFolderPath("Programs")
    }
    
    $StartMenuShortcut = Join-Path $StartMenuPath "AI-Powered SaaS.lnk"
    
    $StartShortcut = $WScriptShell.CreateShortcut($StartMenuShortcut)
    $StartShortcut.TargetPath = "powershell.exe"
    $StartShortcut.Arguments = "-ExecutionPolicy Bypass -File `"$ProjectPath\start_saas.ps1`""
    $StartShortcut.WorkingDirectory = $ProjectPath
    $StartShortcut.Description = "Launch AI-Powered Project Management SaaS Application"
    $StartShortcut.WindowStyle = 1
    $StartShortcut.IconLocation = "$IconPath,0"
    $StartShortcut.Save()
    
    Write-Host "✅ Start Menu shortcut created successfully!" -ForegroundColor Green
    Write-Host "📍 Location: $StartMenuShortcut" -ForegroundColor Cyan
    
} catch {
    Write-Host "⚠️  Could not create Start Menu shortcut: $_" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🎉 Setup Complete!" -ForegroundColor Magenta
Write-Host "You can now launch your AI-Powered SaaS application by:" -ForegroundColor White
Write-Host "  1. Double-clicking the desktop shortcut" -ForegroundColor Green
Write-Host "  2. Searching 'AI-Powered SaaS' in Start Menu" -ForegroundColor Green
Write-Host "  3. Running the PowerShell script directly" -ForegroundColor Green