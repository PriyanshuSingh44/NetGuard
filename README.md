# NetGuard — Wi-Fi Anomaly Detection with Terraform, Ansible & Nagios

**NetGuard** is a beginner-friendly DevOps project for **INT333 (Advanced Configuration Management)** that deploys the existing Wi-Fi Anomaly Detection System onto **one Ubuntu server** using **Terraform**, **Ansible**, and **Nagios Core**.

---

## 1. Architecture Overview

```text
+-------------------------------------------------------------------+
|                   AWS EC2 Ubuntu 24.04 Server                     |
|         Ports: 22 (SSH) | 80 (Nagios) | 5000 (Dashboard)          |
|                                                                   |
|   [ NetGuard (systemd) ]  <---HTTP/Process---  [ Nagios 4 ]       |
|   main.py (:5000) + ML Engine                  CPU / Disk         |
+-------------------------------------------------------------------+
```

## 2. Repository Structure

```text
WIFI-anomaly-detection-system/
├── application/
│   ├── __init__.py
│   ├── aggregator.py       # Flask + Socket.IO dashboard & REST API (/api/health)
│   ├── edge_node.py        # Simulated or live Scapy packet capture & feature extraction
│   ├── config.py           # Environment-based and default configuration
│   ├── main.py             # Single-machine launcher (aggregator + edge nodes)
│   ├── ml_engine.py        # IsolationForest, LOF, and Autoencoder anomaly detection
│   ├── templates/
│   │   └── dashboard.html
│   └── tests/
│       ├── test_anomaly.py # Manual traffic generator for live testing
│       └── test_app.py     # Automated smoke tests
├── terraform/
│   ├── main.tf             # Single Ubuntu EC2 instance + Security Group
│   ├── variables.tf        # Configurable region, instance_type, key_name
│   └── outputs.tf          # Outputs server_public_ip, dashboard_url, nagios_url
├── ansible/
│   ├── inventory.ini       # Target Ubuntu server IP and SSH key path
│   └── deploy.yml          # Installs Python/venv, deploys app, sets up systemd
├── nagios/
│   ├── netguard.cfg        # Host/service checks for port 5000 & Python process
│   └── README.md           # Nagios4 installation, validation, and state guide
├── requirements.txt
└── README.md
```

---

## 3. Running the Application Locally (Simulated vs. Live Mode)

### Simulated Mode (Default — No Admin/Wi-Fi Driver Needed)
Generates synthetic normal and attack traffic (`DoS_Flood`, `Port_Scan`, `Data_Exfil`, `Zero_Day_Burst`):
```bash
python -m application.main --mode simulated
```
Open `http://127.0.0.1:5000` in your browser.

### Live Real-Time Capture Mode
Captures real packets from your host Wi-Fi adapter using Scapy.
- **Windows**: Install [Npcap](https://npcap.com/) and run your terminal **as Administrator**.
- **Linux**: Run with `sudo`.
```bash
python -m application.main --mode live
```

---

## 4. Step 1 — Provision Ubuntu Server with Terraform (AWS EC2)

> **AWS Cost Note**: Default `instance_type` is `t3.micro` (AWS Free Tier eligible for 750 hrs/month on new accounts; otherwise ~$0.0104/hour). Always run `terraform destroy` after your demo to avoid charges.

```bash
cd terraform
terraform init
terraform fmt
terraform validate
terraform plan -var="key_name=<YOUR_AWS_KEY_NAME>"
terraform apply -var="key_name=<YOUR_AWS_KEY_NAME>"
terraform output
```
Note the `server_public_ip` from `terraform output`.

*(To clean up later: `terraform destroy -var="key_name=<YOUR_AWS_KEY_NAME>"`)*

---

## 5. Step 2 — Deploy Application with Ansible

1. Edit `ansible/inventory.ini` and replace `<SERVER_PUBLIC_IP>` and `~/.ssh/your-key.pem` with your EC2 IP and local private key path.
2. Verify Ansible version and SSH connectivity:
   ```bash
   cd ansible
   ansible --version
   ansible all -i inventory.ini -m ping
   ```
3. Run the deployment playbook:
   ```bash
   ansible-playbook -i inventory.ini deploy.yml
   ```
   This installs Python & `venv`, copies `application/`, configures `.env`, creates and starts `netguard.service` (`systemd`), and verifies `http://127.0.0.1:5000/api/health`.

---

## 6. Step 3 — Monitor with Nagios Core

Follow [nagios/README.md](nagios/README.md) on the Ubuntu server to install `nagios4` and add `nagios/netguard.cfg`:
```bash
sudo nagios4 -v /etc/nagios4/nagios.cfg
sudo systemctl reload nagios4
```
Open `http://<SERVER_PUBLIC_IP>/nagios4/` to view:
- **Host Status**: `localhost` (`UP`)
- **Service Status**: CPU Load, Disk Usage, `NetGuard Health API`, `NetGuard Dashboard`, `NetGuard Process`

### Failure & Recovery Demonstration
1. Stop the app on the Ubuntu server: `sudo systemctl stop netguard`
2. Refresh Nagios — the NetGuard services transition to **CRITICAL**.
3. Restart the app: `sudo systemctl start netguard`
4. Refresh Nagios — services return to **OK**.

---

## 7. Testing

Run the Python smoke tests locally:
```bash
python -m unittest discover -s application/tests -v
```
See [docs/test-results.md](docs/test-results.md) and [report/project-report.md](report/project-report.md) for recorded results and INT333 viva notes.
