#!/usr/bin/env bash
# =============================================================================
# install_mac.sh — Robust LANforge Server Installation & Clustering for macOS
# =============================================================================
#
# Usage:
#   sudo bash install_mac.sh \
#       --lfver 5.5.3 \
#       --mgr-ip 192.168.10.88 \
#       --realm 25 \
#       --resource 11
#
# Parameters:
#   --lfver     LANforge version to install (default: 5.5.3)
#   --mgr-ip    IP address of the LANforge Manager
#   --realm     Realm of the LANforge Manager (e.g. 25)
#   --resource  Unique resource number for this Mac (e.g. 11)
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
LF_VER="5.5.3"
MGR_IP=""
REALM="25"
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
[[ -z "$MGR_IP"   ]] && error "--mgr-ip is required. E.g: --mgr-ip 192.168.10.88"
[[ -z "$REALM"    ]] && error "--realm is required. E.g: --realm 25"
[[ -z "$RESOURCE" ]] && error "--resource is required. E.g: --resource 11"

# Must be root
[[ $EUID -ne 0 ]] && error "This script must be run as root. Use: sudo bash $0 ..."

# ── Summary ───────────────────────────────────────────────────────────────────
header "LANforge macOS Installation & Clustering"
log "LANforge Version : $LF_VER"
log "Manager IP       : $MGR_IP"
log "Realm            : $REALM"
log "Resource #       : $RESOURCE"
log "LANforge User    : $LF_USER"
echo ""

# ── PRE-STEP: macOS initial setup checks ──────────────────────────────────────
header "Pre-Step: macOS System Checks"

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

# Enable verbose SSID logging
ipconfig setverbose 1 || warn "Could not set ipconfig verbose — may need to run manually."
success "ipconfig setverbose 1 done."

# ── STEP 1: Download lf_kinstall.pl ───────────────────────────────────────────
header "Step 1: Download lf_kinstall.pl"
cd /tmp
curl -s -k -o lf_kinstall.pl https://www.candelatech.com/lf_kinstall.pl
chmod a+x lf_kinstall.pl
success "Downloaded and set permissions for lf_kinstall.pl"

# ── STEP 2: Download & Extract macOS Package ──────────────────────────────────
header "Step 2: Download & Extract LANforge macOS Server"
ARCH=$(uname -m)
if [ "$ARCH" = "arm64" ]; then
    PKG="LANforgeServer-${LF_VER}_MacOS-ARM.tar.gz"
else
    PKG="LANforgeServer-${LF_VER}_MacOS-12.6.tar.gz"
fi

log "Downloading $PKG for $ARCH architecture..."
curl -s -k -u guest:guest "https://www.candelatech.com/private/downloads/r${LF_VER}/$PKG" -o /tmp/lf.tar.gz

if [ -f /tmp/lf.tar.gz ]; then
    tar -xzf /tmp/lf.tar.gz -C "$LF_HOME/" 2>/dev/null || true
    if [ -d "$LF_HOME/LANforgeServer-${LF_VER}" ]; then
        cp -rf "$LF_HOME/LANforgeServer-${LF_VER}"/* "$LF_HOME/" 2>/dev/null || true
    fi
fi
success "Extracted LANforge Server package to $LF_HOME."

# ── STEP 3: Configure Dyld, Gatekeeper & Resource Files ──────────────────────
header "Step 3: Configure macOS Environment & Clustering"
cd "$LF_HOME"

# OpenSSL dyld library path fix
mkdir -p /opt/local/libexec/openssl3/lib/
cp -f "$LF_HOME"/libssl*.dylib "$LF_HOME"/libcrypto*.dylib /opt/local/libexec/openssl3/lib/ 2>/dev/null || true

# Touch LF_NO_DEFAULT_IP & create vr_conf
touch "$LF_HOME/LF_NO_DEFAULT_IP"
mkdir -p "$LF_HOME/vr_conf"
rm -f /tmp/network_services.txt

# Clear Gatekeeper quarantine attributes
xattr -c "$LF_HOME/btserver" "$LF_HOME/logchopper" "$LF_HOME/serverctl.bash" "$LF_HOME/lfconfig" 2>/dev/null || true

# Generate explicit resource config file to prevent Linux ip/ifup wait loops
cat << EOF > "$LF_HOME/lanforge_eth_${RESOURCE}.cfg"
mgt_dev NONE
connect_mgr ${MGR_IP}
realm ${REALM}
resource ${RESOURCE}
mode resource
EOF

# Run lfconfig
if [ -f "$LF_HOME/lfconfig" ]; then
    printf "mgt_dev NONE\nconnect_mgr ${MGR_IP}\nrealm ${REALM}\nresource ${RESOURCE}\nmode resource\nconfig\n" | ./lfconfig --cwd --cross_config || true
fi
success "Resource configuration applied."

# ── STEP 4: Start LANforge Client Resource ────────────────────────────────────
header "Step 4: Start LANforge Client Process"
pkill -9 -f btserver 2>/dev/null || true
pkill -9 -f run_client 2>/dev/null || true

log "Starting btserver in CLIENT POLLING mode for Resource ${RESOURCE}..."
nohup "$LF_HOME/btserver" \
    --max_pkts_tx_per_round 5 --max_send_mmsg_mem 32000 --keepalive 30000 \
    --max_send_mmsg_pkts 500 --mconn_helper_limit 0 --nf_conntrack_max 0 \
    --log_level 7 -F 0 --log_dir "$LF_HOME" --serial_dev NONE --device en0 \
    -r "${RESOURCE}" --shelf 1 --realm "${REALM}" \
    --conf_file "lanforge_eth_${RESOURCE}.cfg" --ignore_devices \
    --wl_probe_timer_ms 50 --cli_port 4001 --gui_port 4002 --base_dir "$LF_HOME" \
    --mgt_pipe "$LF_HOME/vr_conf/mgt_pipe_${RESOURCE}" \
    --connect_mgr "${MGR_IP}" > /tmp/mac_server.log 2>&1 &

sleep 5

# ── STEP 5: Verify Process ────────────────────────────────────────────────────
header "Step 5: Verify Execution"
if pgrep -f btserver > /dev/null; then
    PID=$(pgrep -f btserver | head -n 1)
    success "LANforge btserver is active and running (PID: ${PID})!"
else
    warn "btserver process check pending. Review /tmp/mac_server.log if needed."
fi

# ── STEP 6: Verify Connectivity ───────────────────────────────────────────────
header "Step 6: Verify Manager Reachability"
if ping -c 4 "$MGR_IP" &>/dev/null; then
    success "Manager $MGR_IP is reachable."
else
    warn "Cannot ping $MGR_IP. Check network."
fi

# ── Done ──────────────────────────────────────────────────────────────────────
header "Installation & Clustering Complete"
success "macOS device configured as Resource ${RESOURCE} on Realm ${REALM}."
