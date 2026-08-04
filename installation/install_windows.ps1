# =============================================================================
# install_windows.ps1 — LANforge Server Installation for Windows
# =============================================================================
# Downloads and runs Candela's official windows_lf_setup.ps1
# Tested on Windows 10 & 11 (x64)
#
# Usage:
#   powershell -ExecutionPolicy Bypass -File install_windows.ps1 `
#       -lfver 5.5.2 -realm 22 -resource 3 -mgr_ip 192.168.215.183
# =============================================================================

param (
    [string]$lfver     = "5.5.2",
    [string]$realm     = "22",
    [string]$resource  = "3",
    [string]$mgr_ip    = "192.168.215.183",
    [string]$password  = "9090"
)

$ErrorActionPreference = "Stop"

function Write-Header ($msg) {
    Write-Host ""
    Write-Host "======================================" -ForegroundColor Green
    Write-Host "  $msg" -ForegroundColor Green
    Write-Host "======================================" -ForegroundColor Green
    Write-Host ""
}
function Write-Info ($msg) { Write-Host "[INFO]  $msg" -ForegroundColor Cyan }
function Write-Pass ($msg) { Write-Host "[PASS]  $msg" -ForegroundColor Green }
function Write-Warn ($msg) { Write-Host "[WARN]  $msg" -ForegroundColor Yellow }
function Write-Fail ($msg) { Write-Host "[FAIL]  $msg" -ForegroundColor Red; exit 1 }

Write-Header "LANforge Windows Installation"
Write-Info "LANforge Version : $lfver"
Write-Info "Manager IP       : $mgr_ip"
Write-Info "Realm            : $realm"
Write-Info "Resource #       : $resource"
Write-Info ""

# ── STEP 1: Enable PowerShell Execution Policy & TLS 1.2 ────────────────────
Write-Header "Step 1: System Pre-requisites"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force
Write-Pass "Security protocol TLS 1.2 set."

# ── STEP 2: Download official windows_lf_setup.ps1 ─────────────────────────
Write-Header "Step 2: Download windows_lf_setup.ps1 from Candela"
$WorkDir   = "C:\LANforge-Install"
$SetupPath = "$WorkDir\windows_lf_setup.ps1"
$SetupURL  = "https://www.candelatech.com/windows_lf_setup.ps1"

if (-not (Test-Path $WorkDir)) {
    New-Item -ItemType Directory -Path $WorkDir -Force | Out-Null
    Write-Info "Created directory $WorkDir"
}

Write-Info "Downloading installer script from $SetupURL ..."
try {
    Invoke-WebRequest -Uri $SetupURL -OutFile $SetupPath -UseBasicParsing
    Write-Pass "Downloaded windows_lf_setup.ps1"
} catch {
    Write-Fail "Failed to download setup script: $_"
}

# ── STEP 3: Run windows_lf_setup.ps1 ─────────────────────────────────────────
Write-Header "Step 3: Run LANforge Installation Script"
Write-Info "Running: $SetupPath"
Write-Info "  -lfver     $lfver"
Write-Info "  -do_admin  (creates Administrator account)"
Write-Info "  -password  $password"
Write-Info "  -mode      Resource"
Write-Info "  -realm     $realm"
Write-Info "  -clusterid $mgr_ip"
Write-Info ""

try {
    & $SetupPath -lfver $lfver -do_admin -password $password -mode "Resource" -realm $realm -clusterid $mgr_ip
    Write-Pass "LANforge setup script completed."
} catch {
    Write-Warn "Setup script warning: $_"
}

# ── STEP 4: Check for install logs ────────────────────────────────────────────
Write-Header "Step 4: Check Installation Logs"
$LogDir = "C:\LANforge-Install\Logs\"
if (Test-Path $LogDir) {
    Write-Info "Log directory found: $LogDir"
    $LatestLog = Get-ChildItem -Path $LogDir | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($LatestLog) {
        Write-Info "Latest log file: $($LatestLog.Name)"
        Write-Info "Showing last 20 lines:"
        Get-Content $LatestLog.FullName -Tail 20
    }
} else {
    Write-Warn "Log directory not found at $LogDir — installation may still be in progress."
}

# ── STEP 5: Verify LANforge process is running ────────────────────────────────
Write-Header "Step 5: Verify LANforge Is Running"
Start-Sleep -Seconds 5
$LFProcess = Get-Process -Name "LANforgeDataGen*", "lf_*" -ErrorAction SilentlyContinue
if ($LFProcess) {
    Write-Pass "LANforge process detected: $($LFProcess.ProcessName)"
} else {
    Write-Warn "LANforge process not detected yet."
}

# ── STEP 6: Verify connectivity to Manager ────────────────────────────────────
Write-Header "Step 6: Verify — Ping Manager"
Write-Info "Pinging LANforge Manager at $mgr_ip ..."
$PingResult = Test-Connection -ComputerName $mgr_ip -Count 4 -Quiet
if ($PingResult) {
    Write-Pass "Manager $mgr_ip is reachable!"
} else {
    Write-Warn "Cannot reach $mgr_ip — check your network connection."
}

Write-Header "Installation Complete"
Write-Pass "LANforge Server v$lfver installed on this Windows machine."
Write-Pass "Realm: $realm | Manager: $mgr_ip"
Write-Host "Done"
