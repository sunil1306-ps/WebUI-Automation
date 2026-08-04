# LANforge Server Automated Parallel Installation Guide

A generic, OS-agnostic guide to install and cluster **LANforge Server** across multiple Linux, Windows, and macOS machines in parallel using Ansible.

---

## 📁 Repository Structure

```
installation/
├── README.md                         # This guide
├── ansible/
│   ├── inventory.ini                 # Edit this with your device IPs, users, and realm info
│   ├── ansible.cfg                   # Ansible defaults
│   ├── site.yml                      # Master parallel installation entry point
│   └── playbooks/
│       ├── ping_all.yml              # Preflight connectivity verification
│       ├── install_linux.yml         # Linux LANforge installation playbook
│       ├── install_windows.yml       # Windows LANforge installation playbook
│       └── install_mac.yml           # macOS LANforge installation playbook
├── install_linux.sh                  # Standalone Linux installer script
├── install_mac.sh                    # Standalone macOS installer script
└── install_windows.ps1              # Standalone Windows PowerShell installer script
```

---

## ⚙️ Phase 0: Control Machine Setup (Run Once)

The **control machine** is the machine you run Ansible from (e.g. the LANforge Manager). Run these one-time commands on it before anything else.

### Install Ansible

```bash
# On Fedora / RHEL
sudo dnf install -y ansible sshpass

# On Ubuntu / Debian
sudo apt update && sudo apt install -y ansible sshpass

# OR via pip (any OS)
pip install ansible
```

### Install Required Python Packages

```bash
# Required for Windows WinRM connectivity
pip install pywinrm requests-ntlm
```

### Install Required Ansible Collections

```bash
# Required for Windows automation (win_ping, win_shell, etc.)
ansible-galaxy collection install ansible.windows
```

---

## 🔧 Phase 1: One-Time Remote Access Setup on Each Target Machine

### 🐧 Linux (Ubuntu / Debian / Fedora)

On each Linux target machine, run:

```bash
# Install SSH server
sudo apt update && sudo apt install -y openssh-server    # Ubuntu/Debian
sudo dnf install -y openssh-server                       # Fedora/RHEL

# Enable and start SSH
sudo systemctl enable --now sshd

# (Optional) Allow password-based SSH if not already enabled
sudo sed -i 's/^#PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config
sudo systemctl restart sshd
```

---

### 🪟 Windows (Windows 10 / 11)

On each Windows target machine, open **PowerShell as Administrator** and run:

```powershell
# 1. Allow WinRM from local accounts (required for basic auth)
Set-ItemProperty -Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System' `
  -Name 'LocalAccountTokenFilterPolicy' -Value 1 -Type DWord

# 2. Create a local admin user for Ansible (replace <username> and <password>)
net user lanforge 9090 /add
net localgroup administrators lanforge /add

# 3. Enable WinRM and Basic authentication
Enable-PSRemoting -Force
winrm set winrm/config/service/auth '@{Basic="true"}'
winrm set winrm/config/service '@{AllowUnencrypted="true"}'

# 4. Allow ICMP ping responses through Windows Firewall
Enable-NetFirewallRule -Name FPS-ICMP4-ERQ-In
```

---

### 🍎 macOS (Monterey / Ventura / Sonoma — Intel or Apple Silicon)

On each macOS target machine:

1. Open **System Settings** → **General** → **Sharing**.
2. Enable **Remote Login** (SSH).
3. Open Terminal and run:

```bash
# Ensure SSH is started
sudo launchctl load -w /System/Library/LaunchDaemons/ssh.plist

# If running Apple Silicon (arm64): clear Gatekeeper quarantine on LANforge binaries
# (Run this AFTER LANforge is installed)
sudo xattr -cr /Users/lanforge
sudo codesign --force --deep --sign - /Users/lanforge/btserver
sudo codesign --force --deep --sign - /Users/lanforge/logchopper
```

> **Note for Apple Silicon:** macOS blocks unsigned binaries with `Killed: 9`. The codesign commands above are mandatory for LANforge to start on arm64 Macs. This is handled automatically by `install_mac.yml`.

---

## 📝 Phase 2: Configure Inventory

Edit `ansible/inventory.ini` to match your environment:

```ini
# LANforge Manager
[manager]
lanforge-mgr  ansible_host=<MANAGER_IP>  ansible_user=<MANAGER_USER>

# Linux Laptops
[linux_devices]
linux-01  ansible_host=<LINUX_IP>  ansible_user=<LINUX_USER>  lf_resource=2  lf_realm=<REALM>
# Add as many devices as you want with the same format as above

[linux_devices:vars]
ansible_ssh_pass=<PASSWORD>
ansible_become_pass=<PASSWORD>
ansible_ssh_common_args='-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null'
lf_ver=5.5.3
mgr_ip=<MANAGER_IP>
mgt_dev=<ETHERNET_INTERFACE>     # e.g. enp1s0, eth0

# Windows Laptops
[windows_devices]
win-01  ansible_host=<WINDOWS_IP>  ansible_user=<WINDOWS_USER>  ansible_password=<PASSWORD>  lf_resource=3  lf_realm=<REALM>
# Add as many devices as you want with the same format as above

[windows_devices:vars]
ansible_connection=winrm
ansible_winrm_transport=basic
ansible_winrm_server_cert_validation=ignore
ansible_port=5985
lf_ver=5.5.3
mgr_ip=<MANAGER_IP>

# macOS Laptops
[mac_devices]
mac-01  ansible_host=<MAC_IP>  ansible_user=<MAC_USER>  lf_resource=4  lf_realm=<REALM>
# Add as many devices as you want with the same format as above

[mac_devices:vars]
ansible_ssh_pass=<PASSWORD>
ansible_become=true
ansible_become_password=<PASSWORD>
ansible_ssh_common_args='-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null'
lf_ver=5.5.3
mgr_ip=<MANAGER_IP>

# Group all laptops together
[all_laptops:children]
linux_devices
windows_devices
mac_devices
```

> **Important:** Resource numbers (`lf_resource`) must be **unique** across all devices. All devices must share the same `lf_realm` number as the LANforge Manager.

---

## 📡 Phase 3: Verify Connectivity

Run the preflight connectivity check to confirm Ansible can reach all devices before starting installation:

```bash
cd /path/to/installation/ansible
ansible-playbook -i inventory.ini playbooks/ping_all.yml
```

### Expected Output (all `failed=0`):
```text
PLAY RECAP *************************************************************
linux-01   : ok=1    changed=0    unreachable=0    failed=0
mac-01     : ok=1    changed=1    unreachable=0    failed=0
win-01     : ok=1    changed=0    unreachable=0    failed=0
```

If any device shows `unreachable=1` or `failed=1`, check:
- SSH is running on Linux / macOS targets.
- WinRM is enabled on Windows targets.
- Credentials in `inventory.ini` are correct.
- Firewall is not blocking port `22` (SSH) or `5985` (WinRM).

---

## ⚡ Phase 4: Run Parallel Installation & Clustering

Once all connectivity checks pass, trigger the full installation across all devices in parallel with one command:

```bash
cd /path/to/installation/ansible
ansible-playbook -i inventory.ini site.yml
```

To install on a specific OS only:

```bash
# Linux only
ansible-playbook -i inventory.ini site.yml --limit linux_devices

# Windows only
ansible-playbook -i inventory.ini site.yml --limit windows_devices

# macOS only
ansible-playbook -i inventory.ini site.yml --limit mac_devices
```

---

## 🔍 Phase 5: Verify Cluster Status

After installation completes, verify all devices are actively registered with the LANforge Manager.

### Via Manager CLI

On the LANforge Manager machine, run:

```bash
# Replace 1 2, 1 3, 1 4 with your actual shelf and resource numbers
printf 'show_res 1 2\nshow_res 1 3\nshow_res 1 4\n' | nc -w 3 localhost 4001
```

### Expected Successful Output (`RSLT: 0` for each device):
```text
RES_PROFILE-1.2::[BLANK]   >>RSLT: 0  Cmd: 'show_res' '1' '2'   (Clustered)
RES_PROFILE-1.3::[BLANK]   >>RSLT: 0  Cmd: 'show_res' '1' '3'   (Clustered)
RES_PROFILE-1.4::[BLANK]   >>RSLT: 0  Cmd: 'show_res' '1' '4'   (Clustered)
```

If a device shows `PHANTOM` state, restart the LANforge server on that device:

```bash
# Linux / macOS
sudo /home/lanforge/serverctl.bash restart

# Windows (run in PowerShell as Admin)
Stop-Process -Name btserver -Force -ErrorAction SilentlyContinue
Start-Process "C:\Program Files (x86)\LANforge-Server\btserver.exe"
```

