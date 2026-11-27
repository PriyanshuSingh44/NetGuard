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

## 3. Configure Keys & Environment (`.env`)

Copy `.env-example` to `.env` and add your AWS credentials, EC2 key pair name, SSH key path, and application `SECRET_KEY`:
```bash
cp .env-example .env
```
Before running Terraform or Ansible in your WSL2/Linux shell, load `.env` so `AWS_*`, `TF_VAR_*`, `ANSIBLE_PRIVATE_KEY_FILE`, and `SECRET_KEY` are exported:
```bash
set -a && source .env && set +a
```

## 4. Running the Application Locally (Simulated vs. Live Mode)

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

## 5. Step 1 — Provision Ubuntu Server with Terraform (AWS EC2)

> **AWS Cost Note**: Default `instance_type` is `t3.micro` (AWS Free Tier eligible for 750 hrs/month on new accounts; otherwise ~$0.0104/hour). Always run `terraform destroy` after your demo to avoid charges.

With `.env` loaded (`set -a && source .env && set +a`), Terraform automatically reads `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `TF_VAR_aws_region`, and `TF_VAR_key_name`:
```bash
cd terraform
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
terraform output
```
Note the `server_public_ip` from `terraform output`.

*(To clean up later: `terraform destroy`)*

---

## 6. Step 2 — Deploy Application with Ansible

1. Edit `ansible/inventory.ini` and replace `<SERVER_PUBLIC_IP>` with your EC2 IP (if `ANSIBLE_PRIVATE_KEY_FILE` is exported from `.env`, Ansible uses it automatically).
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
   This installs Python & `venv`, copies `application/`, writes `/opt/netguard/.env` using your exported `SECRET_KEY` and settings, creates and starts `netguard.service` (`systemd`), and verifies `http://127.0.0.1:5000/api/health`.

---

## 7. Step 3 — Monitor with Nagios Core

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

## 8. Testing

Run the Python smoke tests locally:
```bash
python -m unittest discover -s application/tests -v
```