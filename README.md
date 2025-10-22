# PKI Certificate Automation with Ansible - Demo Project

This project demonstrates how Ansible can be used to automate certificate enrollment from a PKI service to Linux devices, addressing both immediate test cases and future DevOps/IoT scaling needs.

## Executive Summary

This home lab demonstration proves that Ansible can effectively:
1. **Enroll certificates via REST API** (Test Case 1) - Direct integration with PKI services
2. **Install and configure ACME clients** (Test Case 2) - Automated enrollment and renewal
3. **Scale dynamically** - Auto-discover devices and manage certificates across growing infrastructure
4. **Support DevOps/IoT** - Designed patterns applicable to container orchestration, cloud deployments, and IoT device management

## Project Architecture

```
┌─────────────┐
│   Ansible   │  (Your - Control Node)
│  Controller │
└──────┬──────┘
       │
       │ Dynamic Inventory (Auto-discovers devices)
       │
       ├──────────────┬──────────────┬──────────────┐
       │              │              │              │
   ┌───▼───┐      ┌───▼────┐    ┌───▼────┐    ┌───▼────┐
   │ PKI   │      │Client 1│    │Client 2│    │  IoT   │
   │Server │      │        │    │        │    │        │
   │       │      └────────┘    └────────┘    └────────┘
   └───────┘
   omarchy        REST API        ACME         Scalable
                  Enrollment      Enrollment    to 1000s
```

## Directory Structure

```
.
├── README.md                           # This file
├── ansible.cfg                         # Ansible configuration
├── inventory/
│   ├── hosts.yml                       # Static inventory (optional)
│   └── dynamic_inventory/
│       └── network_discovery.py        # Dynamic inventory script
├── playbooks/
│   ├── setup_pki_server.yml            # Install Step-CA PKI server
│   ├── rest_api_enrollment.yml         # Test Case 1: REST API
│   ├── acme_enrollment_simple.yml      # Test Case 2: ACME
│   └── test_connection.yml             # Connectivity test
└── roles/                              # (Future: Reusable roles)
```

## Test Cases Demonstrated

### Test Case 1: REST API Certificate Enrollment

**Objective**: Demonstrate Ansible can natively call a PKI REST API to issue certificates.

**Playbook**: `playbooks/rest_api_enrollment.yml`

**What it does**:
1. Installs step-cli on target Linux devices
2. Downloads the root CA certificate
3. Generates a private key
4. Calls the PKI REST API to request a certificate
5. Verifies the certificate was issued correctly

**Run it**:
```bash
ansible-playbook -i inventory/dynamic_inventory/network_discovery.py playbooks/rest_api_enrollment.yml
```

**Key Features for PKI Vendors**:
- Direct REST API integration (no intermediary agents)
- Supports any PKI with REST endpoints
- Certificate details logged and verifiable
- Can be integrated into CI/CD pipelines

### Test Case 2: ACME Client Installation and Configuration

**Objective**: Install an ACME client and configure automated enrollment and renewal.

**Playbook**: `playbooks/acme_enrollment_simple.yml`

**What it does**:
1. Installs ACME client (step-cli for home lab, certbot in production)
2. Enrolls certificates automatically
3. Creates renewal scripts
4. Configures cron jobs for automatic renewal (every 12 hours)

**Run it**:
```bash
ansible-playbook -i inventory/dynamic_inventory/network_discovery.py playbooks/acme_enrollment_simple.yml
```

**Key Features for PKI Vendors**:
- Automated enrollment (like Let's Encrypt)
- Auto-renewal before expiration
- Production-ready for ACME-compliant PKI services
- Zero-touch certificate management

## Dynamic Inventory

**File**: `inventory/dynamic_inventory/network_discovery.py`

This Python script demonstrates how Ansible can auto-discover devices for certificate enrollment.

**Current Implementation**:
- Discovers hosts from SSH config
- Categorizes hosts (PKI server vs. clients)
- Identifies which hosts need certificates

**Production Potential** (what you can customize for customers):
```python
# Query your PKI database
devices_needing_certs = query_pki_db("SELECT * FROM devices WHERE cert_expires < NOW() + INTERVAL 30 DAYS")

# Query cloud providers
aws_instances = boto3.client('ec2').describe_instances()

# Query IoT device registry
iot_devices = iot_api.get_registered_devices()

# Query CMDB/Asset management
devices = cmdb_api.get_linux_servers()
```

**Run it**:
```bash
./inventory/dynamic_inventory/network_discovery.py --list
ansible -i inventory/dynamic_inventory/network_discovery.py all -m ping
```

## Scalability for DevOps and IoT

### DevOps Use Cases

**Container Orchestration**:
```bash
# Discover Kubernetes nodes needing certs
ansible-playbook -i k8s_inventory.py enroll_k8s_certs.yml
```

**Multi-Cloud Deployments**:
- AWS EC2 instances
- Azure VMs
- GCP Compute Engines
- On-premise servers
All managed from one Ansible control plane.

**CI/CD Integration**:
```yaml
# .github/workflows/deploy.yml
- name: Enroll certificates on new deployments
  run: ansible-playbook -i dynamic_inventory.py rest_api_enrollment.yml --limit newly_deployed
```

### IoT Use Cases

**Large-Scale IoT Device Management**:
- Enroll thousands of IoT devices simultaneously
- Rotate certificates before expiration
- Track certificate status in PKI database

**Example IoT Patterns**:
```bash
# Enroll all IoT devices in a factory
ansible-playbook -i iot_inventory.py enroll_certs.yml --limit factory_floor_1

# Renew certificates for devices expiring in 7 days
ansible-playbook -i pki_db_inventory.py renew_certs.yml --limit expiring_soon

# Emergency cert revocation and re-enrollment
ansible-playbook -i iot_inventory.py emergency_rekey.yml --limit compromised_devices
```

## PKI Server Setup

**Playbook**: `playbooks/setup_pki_server.yml`

This playbook installs Step-CA (Smallstep Certificate Authority) which provides:
- REST API for certificate operations
- ACME server compatibility
- Production-ready PKI infrastructure

**Run it**:
```bash
ansible-playbook -i inventory/dynamic_inventory/network_discovery.py playbooks/setup_pki_server.yml
```

**Replace with your PKI**:
The playbooks are designed to work with any PKI service. Simply update:
- `ca_url`: Your PKI API endpoint
- Authentication method (API key, OAuth, etc.)
- Certificate request format

## Quick Start Guide

### Prerequisites
- Ansible 2.9+ installed
- SSH access to target Linux machines
- Python 3.6+ on target machines

### Step 1: Clone and Configure
```bash
cd ansible-t
# Update inventory with your machines
```

### Step 2: Test Connectivity
```bash
ansible -i inventory/dynamic_inventory/network_discovery.py all -m ping
```

### Step 3: Set Up PKI Server (Optional - for demo)
```bash
ansible-playbook -i inventory/dynamic_inventory/network_discovery.py playbooks/setup_pki_server.yml
```

### Step 4: Run Test Cases
```bash
# Test Case 1: REST API
ansible-playbook -i inventory/dynamic_inventory/network_discovery.py playbooks/rest_api_enrollment.yml

# Test Case 2: ACME
ansible-playbook -i inventory/dynamic_inventory/network_discovery.py playbooks/acme_enrollment_simple.yml
```

## Demo Results

### Test Case 1 Results
```
Certificate enrolled successfully via REST API!
Host: pi
Subject: pi.homelab.local
Issuer: HomeLabCA Intermediate CA
Valid: 24 hours
Location: /etc/ssl/pi/pi.crt
```

### Test Case 2 Results
```
Certificate enrolled successfully (ACME-style)!
Host: omarchy1
Domain: omarchy1.acme.local
Auto-Renewal: Every 12 hours via cron
Location: /etc/acme/omarchy1.acme.local/cert.pem
```

## Security Considerations

1. **SSH Key Management**: Uses key-based authentication (no passwords)
2. **Passwordless sudo**: Configured for automation (adjust per security policy)
3. **Certificate Storage**: Private keys stored with 0600 permissions
4. **CA Trust**: Root CA certificates verified via fingerprint
5. **API Credentials**: Currently hardcoded for demo (use Ansible Vault in production)

### Production Hardening
```yaml
# Use Ansible Vault for secrets
ansible-vault create secrets.yml
# Store: ca_url, api_keys, passwords

# Reference in playbooks:
vars_files:
  - secrets.yml
```


