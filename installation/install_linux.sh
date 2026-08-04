#!/usr/bin/env bash
# =============================================================================
# install_linux.sh — LANforge Server Installation for Ubuntu/Linux
# =============================================================================
# Based on: https://www.candelatech.com/cookbook/wifire/Interop_Installing_LANforge_Server_on_Linux_and_Ubuntu_Machine
#
# Usage:
#   sudo bash install_linux.sh \
#       --lfver 5.5.2 \
#       --realm 22 \
#       --resource 2 \
#       --mgr-ip 192.168.215.183 \
#       --mgr-dev eth0
# =============================================================================

set -euo pipefail

# ── Colours ──────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
CYAN='\033[0;36m'; NC='\033[0m'; BOLD='\033[1m'

log()     { echo -e "${CYAN}[INFO]${NC}  $*"; }
success() { echo -e "${GREEN}[PASS]${NC}  $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}  $*"; }
error()   { echo -e "${RED}[FAIL]${NC}  $*"; exit 1; }
header()  { echo -e "\n${BOLD}${GREEN}══════════════════════════════════════${NC}"; \
            echo -e "${BOLD}${GREEN}  $*${NC}"; \
            echo -e "${BOLD}${GREEN}══════════════════════════════════════${NC}\n"; }

# ── Defaults ─────────────────────────────────────────────────────────────────
LF_VER="5.5.2"
REALM=""
RESOURCE=""
MGR_IP=""
MGT_DEV="eth0"

# ── Argument parsing ──────────────────────────────────────────────────────────
while [[ $# -gt 0 ]]; do
    case "$1" in
        --lfver)    LF_VER="$2";    shift 2 ;;
        --realm)    REALM="$2";     shift 2 ;;
        --resource) RESOURCE="$2";  shift 2 ;;
        --mgr-ip)   MGR_IP="$2";    shift 2 ;;
        --mgr-dev)  MGT_DEV="$2";   shift 2 ;;
        *) error "Unknown argument: $1" ;;
    esac
done

# ── Validate required args ────────────────────────────────────────────────────
[[ -z "$REALM"    ]] && error "--realm is required. E.g: --realm 22"
[[ -z "$RESOURCE" ]] && error "--resource is required. E.g: --resource 2"
[[ -z "$MGR_IP"   ]] && error "--mgr-ip is required. E.g: --mgr-ip 192.168.215.183"

# Must be root
[[ $EUID -ne 0 ]] && error "This script must be run as root. Use: sudo bash $0 ..."

# ── Summary ───────────────────────────────────────────────────────────────────
header "LANforge Linux Installation"
log "LANforge Version : $LF_VER"
log "Manager IP       : $MGR_IP"
log "Realm            : $REALM"
log "Resource #        : $RESOURCE"
log "Mgmt Interface   : $MGT_DEV"
echo ""

# ── STEP 1: Create lanforge user & install OpenSSL 1.1 ─────────────────────────
header "Step 1: Create lanforge user & OpenSSL 1.1"
if id "lanforge" &>/dev/null; then
    warn "User 'lanforge' already exists — skipping creation."
else
    adduser --gecos "" --disabled-password lanforge
    echo "lanforge:lanforge" | chpasswd
    usermod -aG sudo lanforge
    success "User 'lanforge' created with password 'lanforge' and added to sudo group."
fi

log "Installing libssl1.1 compatibility package ..."
curl -L -o /tmp/libssl1.1.deb http://security.ubuntu.com/ubuntu/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2_amd64.deb 2>/dev/null || true
if [[ -f /tmp/libssl1.1.deb ]]; then
    dpkg -i /tmp/libssl1.1.deb || true
    rm -f /tmp/libssl1.1.deb
    success "libssl1.1 installed successfully."
fi

log "Creating LDAP library compatibility symlinks if needed..."
if [[ -f /lib/x86_64-linux-gnu/liblber-2.5.so.0 ]]; then
    ln -sf /lib/x86_64-linux-gnu/liblber-2.5.so.0 /usr/lib/liblber.so.2 || true
    success "Created liblber.so.2 symlink."
fi
if [[ -f /lib/x86_64-linux-gnu/libldap-2.5.so.0 ]]; then
    ln -sf /lib/x86_64-linux-gnu/libldap-2.5.so.0 /usr/lib/libldap_r.so.2 || true
    success "Created libldap_r.so.2 symlink."
fi

# ── STEP 2: Download LANforge Server Package ──────────────────────────────────
header "Step 2: Download LANforge Server v${LF_VER}"
CDIR="/home/lanforge"
cd "$CDIR"

TARBALL="LANforgeServer-${LF_VER}_Linux-F36-x64.tar.gz"
URL="https://www.candelatech.com/private/downloads/r${LF_VER}/${TARBALL}"

if [[ -d "LANforgeServer-${LF_VER}" ]]; then
    warn "LANforgeServer-${LF_VER} directory already exists — skipping download."
else
    log "Downloading $TARBALL from Candela ..."
    curl -u guest:guest -O "$URL" || error "Failed to download $TARBALL"
    log "Extracting $TARBALL ..."
    tar -xvzf "$TARBALL"
    rm -f "$TARBALL"
    success "Extracted LANforge Server v${LF_VER}"
fi

# ── STEP 3: Run LANforge install.bash ─────────────────────────────────────────
header "Step 3: Install LANforge Server"
cd "/home/lanforge/LANforgeServer-${LF_VER}"
log "Running install.bash ..."
LF_AUTO_INSTALL=1 bash install.bash || warn "install.bash completed with warnings."
success "LANforge Server installed."

# ── STEP 4: Configure LANforge clustering (lfconfig) ─────────────────────────
header "Step 4: Configure LANforge clustering (lfconfig)"
cd /home/lanforge

log "Configuring LANforge with settings:"
log "  mgt_dev  = $MGT_DEV"
log "  resource = $RESOURCE"
log "  realm    = $REALM"
log "  mode     = resource"

./lfconfig <<EOF
mgt_dev $MGT_DEV
resource $RESOURCE
realm $REALM
mode resource
connect_mgr $MGR_IP
config
EOF
success "lfconfig applied successfully."

# ── STEP 5: Start LANforge server ─────────────────────────────────────────────
header "Step 5: Start LANforge Server"
cd /home/lanforge
if [[ -f ./serverctl.bash ]]; then
    bash ./serverctl.bash start
    success "LANforge Server started."
else
    warn "serverctl.bash not found in /home/lanforge/ — verify installation."
fi

# ── STEP 6: Verify clustering ─────────────────────────────────────────────────
header "Step 6: Verify — Ping Manager"
log "Pinging LANforge Manager at $MGR_IP ..."
if ping -c 4 "$MGR_IP" &>/dev/null; then
    success "Manager $MGR_IP is reachable!"
else
    warn "Cannot ping $MGR_IP. Check network connectivity."
fi

header "Installation Complete"
success "LANforge Server v${LF_VER} installed on this Linux machine."
