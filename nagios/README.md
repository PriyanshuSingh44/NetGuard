# Nagios Core Setup for NetGuard

Nagios Core runs on the same Ubuntu server to monitor server health (`localhost`: CPU load, disk usage, availability) and the NetGuard web application (port `5000` + Python process).

## 1. Install Nagios Core on Ubuntu 24.04
```bash
sudo apt update
sudo apt install -y nagios4 nagios-plugins-basic nagios-plugins-standard apache2-utils
sudo a2enmod cgi rewrite
sudo htpasswd -c /etc/nagios4/htdigest.users nagiosadmin
sudo systemctl enable --now nagios4 apache2
```

## 2. Add NetGuard Monitoring Checks
Copy `nagios/netguard.cfg` to `/etc/nagios4/conf.d/netguard.cfg`:
```bash
sudo cp nagios/netguard.cfg /etc/nagios4/conf.d/netguard.cfg
```

Built-in Ubuntu `nagios4` already monitors `localhost` CPU load (`check_load`) and disk usage (`check_disk`). `netguard.cfg` adds:
- **NetGuard Health API** (`check_http` on port `5000` `/api/health`)
- **NetGuard Dashboard** (`check_http` on port `5000` `/`)
- **NetGuard Process** (`check_procs` matching `application.main`)

## 3. Validate and Reload Nagios
```bash
sudo nagios4 -v /etc/nagios4/nagios.cfg
sudo systemctl reload nagios4
```

## 4. Understanding Nagios States (Viva Reference)
- **OK (Green)**: Service is reachable and within normal thresholds.
- **WARNING (Yellow)**: Threshold exceeded warning limit (e.g., high CPU load or slow HTTP response).
- **CRITICAL (Red)**: Service is down or failed (e.g., `netguard` stopped).
- **UNKNOWN (Orange)**: Plugin could not determine state (e.g., invalid arguments or missing plugin).

## 5. Manual Failure & Recovery Demonstration
1. Stop the application manually:
   ```bash
   sudo systemctl stop netguard
   ```
2. Refresh Nagios (`http://<SERVER_IP>/nagios4/`) — after ~1–3 minutes, **NetGuard Health API**, **Dashboard**, and **Process** turn **CRITICAL**.
3. Start the application again:
   ```bash
   sudo systemctl start netguard
   ```
4. Refresh Nagios — all services return to **OK**.
