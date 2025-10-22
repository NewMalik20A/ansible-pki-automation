#!/usr/bin/env python3
"""
Dynamic Inventory Script for PKI Certificate Management
Discovers Linux hosts on the network and categorizes them for certificate operations.

Usage:
  ./network_discovery.py --list
  ./network_discovery.py --host <hostname>
"""

import json
import sys
import argparse
import subprocess

def discover_hosts():

    hosts = {}

    try:
        ssh_config = subprocess.run(
            ['cat', '/Users/mac-p/.ssh/config'],
            capture_output=True,
            text=True
        )

        current_host = None
        for line in ssh_config.stdout.split('\n'):
            line = line.strip()

            if line.startswith('Host ') and not '*' in line:
                current_host = line.split()[1]
                hosts[current_host] = {}

            elif current_host and line.startswith('HostName'):
                hosts[current_host]['ansible_host'] = line.split()[1]

            elif current_host and line.startswith('User'):
                hosts[current_host]['ansible_user'] = line.split()[1]

            elif current_host and line.startswith('IdentityFile'):
                hosts[current_host]['ansible_ssh_private_key_file'] = line.split()[1]

        for host in hosts:
            if 'ansible_host' in hosts[host]:
                hosts[host]['ansible_port'] = 22

    except Exception as e:
        print(f"Error discovering hosts: {e}", file=sys.stderr)

    return hosts


def categorize_hosts(hosts):

    groups = {
        'pki_server': {
            'hosts': [],
            'vars': {
                'role': 'certificate_authority'
            }
        },
        'pki_clients': {
            'hosts': [],
            'vars': {
                'role': 'certificate_client'
            }
        },
        'cert_needed': {
            'hosts': [],
            'vars': {
                'cert_status': 'missing'
            }
        },
        'all': {
            'hosts': list(hosts.keys())
        }
    }

    for hostname in hosts.keys():
        if hostname == 'omarchy':
            # Designate as PKI server (only exact match)
            groups['pki_server']['hosts'].append(hostname)
        else:
            # Other hosts are clients needing certificates
            groups['pki_clients']['hosts'].append(hostname)
            groups['cert_needed']['hosts'].append(hostname)

    return groups


def list_inventory():
    hosts = discover_hosts()
    groups = categorize_hosts(hosts)

    inventory = groups.copy()
    inventory['_meta'] = {
        'hostvars': hosts
    }

    return inventory


def host_vars(hostname):
    hosts = discover_hosts()
    return hosts.get(hostname, {})


def main():
    parser = argparse.ArgumentParser(description='Dynamic Inventory for PKI Management')
    parser.add_argument('--list', action='store_true', help='List all hosts')
    parser.add_argument('--host', help='Get variables for specific host')

    args = parser.parse_args()

    if args.list:
        inventory = list_inventory()
        print(json.dumps(inventory, indent=2))
    elif args.host:
        host_data = host_vars(args.host)
        print(json.dumps(host_data, indent=2))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
