#!/usr/bin/env bash
# =============================================================================
# install_mac.sh — LANforge Server Installation for macOS
# =============================================================================
# Based on: https://www.candelatech.com/cookbook/wifire/Interop_Installing_LANforge_Server_on_MacOS_Machine
# Requires: LANforge GUI version 5.4.6 and above (tested with 5.5.2)
#
# Usage:
#   sudo bash install_mac.sh \
#       --lfver 5.5.2 \
#       --mgr-ip 192.168.200.239 \
#       --realm 41 \
#       --resource 44
#
# Parameters:
#   --lfver     LANforge version to install (default: 5.5.2)
#   --mgr-ip    IP address of the LANforge Manager
#   --realm     Realm of the LANforge Manager (e.g. 41)
#   --resource  Unique resource number for this Mac (e.g. 44)
# =============================================================================

set -euo pipefail

# ── Colours ───────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
CYAN='\033[0;36m'; NC='\033[0m'; BOLD='\033[1m'

log()     { echo -e "${CYAN}[INFO]${NC}  $*"; }
success() { echo -e "${GREEN}[PASS]${NC}  $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}  $*"; }
error()   { echo -e "${RED}[FAIL]${NC}  $*"; exit 1; }
header()  { echo -e "\n${BOLD}${GREEN}══════════════════════════════════════${NC}"; \
            echo -e "${BOLD}${GREEN}  $*${NC}"; \
            echo -e "${BOLD}${GREEN}══════════════════════════════════════${NC}\n"; }

# ── Defaults ──────────────────────────────────────────────────────────────────
LF_VER="5.5.2"
MGR_IP=""
REALM=""
RESOURCE=""
LF_USER="lanforge"
LF_HOME="/Users/lanforge"

# ── Argument parsing ──────────────────────────────────────────────────────────
while [[ $# -gt 0 ]]; do
    case "$1" in
        --lfver)    LF_VER="$2";    shift 2 ;;
        --mgr-ip)   MGR_IP="$2";    shift 2 ;;
        --realm)    REALM="$2";     shift 2 ;;
        --resource) RESOURCE="$2";  shift 2 ;;
        *) error "Unknown argument: $1" ;;
    esac
done

# ── Validate required args ────────────────────────────────────────────────────
[[ -z "$MGR_IP"   ]] && error "--mgr-ip is required. E.g: --mgr-ip 192.168.200.239"
[[ -z "$REALM"    ]] && error "--realm is required. E.g: --realm 41"
[[ -z "$RESOURCE" ]] && error "--resource is required. E.g: --resource 44"

# Must be root
[[ $EUID -ne 0 ]] && error "This script must be run as root. Use: sudo bash $0 ..."

# ── Summary ───────────────────────────────────────────────────────────────────
header "LANforge macOS Installation"
log "LANforge Version : $LF_VER"
log "Manager IP       : $MGR_IP"
log "Realm            : $REALM"
log "Resource #        : $RESOURCE"
log "LANforge User    : $LF_USER"
echo ""

# ── PRE-STEP: macOS initial setup checks ──────────────────────────────────────
header "Pre-Step: macOS System Checks"

# Check user account (lanforge or candela)
if id "lanforge" &>/dev/null; then
    LF_USER="lanforge"
    LF_HOME="/Users/lanforge"
    success "User '$LF_USER' exists."
elif id "candela" &>/dev/null; then
    LF_USER="candela"
    LF_HOME="/Users/candela"
    warn "User 'lanforge' not found — using existing user '$LF_USER' ($LF_HOME)."
else
    LF_USER="$(logname 2>/dev/null || echo root)"
    LF_HOME="/Users/$LF_USER"
    warn "Using user '$LF_USER' ($LF_HOME)."
fi

# Enable verbose SSID logging (prevent SSIDs from being reported as <redacted>)
log "Enabling verbose IP config logging (sudo ipconfig setverbose 1) ..."
ipconfig setverbose 1 || warn "Could not set ipconfig verbose — may need to run manually."
success "ipconfig setverbose 1 done."

# ── STEP 1: Become root and download lf_kinstall.pl ──────────────────────────
header "Step 1: Download lf_kinstall.pl from Candela"
cd /tmp
log "Downloading lf_kinstall.pl ..."
curl -o lf_kinstall.pl https://www.candelatech.com/lf_kinstall.pl
success "Downloaded lf_kinstall.pl"

# ── STEP 2: Set executable permissions ───────────────────────────────────────
header "Step 2: Set Executable Permissions"
chmod a+x lf_kinstall.pl
success "chmod a+x lf_kinstall.pl done."

# ── STEP 3: Run lf_kinstall.pl --do_all_ct ───────────────────────────────────
header "Step 3: Install LANforge Server (lf_kinstall.pl --do_all_ct)"
log "Running: ./lf_kinstall.pl --do_all_ct --lfver $LF_VER"
log "This installs all Candela Technologies components. This may take several minutes..."
/tmp/lf_kinstall.pl --do_all_ct --lfver "$LF_VER"
success "lf_kinstall.pl --do_all_ct completed."

# ── STEP 4: Configure LANforge (lfconfig) ─────────────────────────────────────
header "Step 4: Configure LANforge Clustering (lfconfig)"
cd "$LF_HOME"

log "Configuring LANforge with:"
log "  connect_mgr = $MGR_IP:4002"
log "  realm       = $REALM"
log "  resource    = $RESOURCE"
log "  mode        = resource"

./lfconfig <<EOF
connect_mgr $MGR_IP:4002
realm $REALM
resource $RESOURCE
mode resource
config
EOF
success "lfconfig applied successfully."

# ── STEP 5: Start LANforge server ─────────────────────────────────────────────
header "Step 5: Start LANforge Server"
cd "$LF_HOME"
log "Starting LANforge via serverctl.bash start ..."
bash ./serverctl.bash start
success "LANforge server started."

# ── STEP 6: Verify connectivity to Manager ────────────────────────────────────
header "Step 6: Verify — Ping Manager"
log "Pinging LANforge Manager at $MGR_IP ..."
if ping -c 4 "$MGR_IP" &>/dev/null; then
    success "Manager $MGR_IP is reachable!"
else
    warn "Cannot ping $MGR_IP. Check your network settings."
    warn "LANforge server is running — verify manually in the GUI."
fi

# ── Done ──────────────────────────────────────────────────────────────────────
header "Installation Complete"
success "LANforge Server v${LF_VER} installed on this macOS machine."
success "Realm: $REALM | Resource: $RESOURCE | Manager: $MGR_IP"
echo ""
log "Next steps:"
log "  1. Open LANforge Manager GUI on the manager machine ($MGR_IP)"
log "  2. Go to Port Manager tab — this Mac should appear as clustered"
log "  3. Resource Manager tab will show this Mac with Resource ID $RESOURCE"
log "  4. en0 port can now be used as a station for traffic tests"
echo ""
log "Notes:"
log "  - Screen Sharing and Remote Login should be enabled in System Settings → Sharing"
log "  - Auto-login for 'lanforge' user should be enabled in System Settings → Users & Groups"
log "  - Energy settings: enable 'start up automatically after power failure'"
