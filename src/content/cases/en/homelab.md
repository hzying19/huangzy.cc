---
title: "Personal infrastructure lab in two countries"
summary: "Virtualization hosts, software routers, a cloud VPS and container services in Japan and China. Subnet migration, zero-trust remote access, Linux hardening, and automated upgrades with rollback."
period: "2026 –"
role: "Everything: design, build, operation"
stack: ["Proxmox VE", "KVM", "LXC", "Linux", "OpenWrt", "nftables", "WireGuard", "Tailscale", "Cloudflare Tunnel", "Docker Compose", "systemd", "Python", "Bash", "Kubernetes"]
metrics:
  - { value: "2", label: "countries" }
  - { value: "0", label: "open inbound ports for remote access" }
  - { value: "Auto", label: "upgrade + rollback" }
order: 12
kind: cloud
---

## What it is

A small production-like environment that I run every day: Proxmox VE hosts with KVM VMs and LXC containers (software routers, a Windows work machine, a 1-master/2-worker Kubernetes test cluster), a hardened cloud VPS, and container services.

## Highlights

### Network
Two sites used the same subnet, which broke site-to-site routing. I planned and did a full subnet migration (gateway, DHCP, static IPs, DNS). Before each step I checked the routing table and made sure there was a way back.

### Troubleshooting
`apt update` failed on one host. The root cause was an old gateway DNS left in `resolv.conf`, hidden because Tailscale's DNS answered first. I also fixed missing kernel modules after a kernel upgrade without reboot.

### Zero-trust remote access
Behind carrier-grade NAT, remote desktop goes through Cloudflare Tunnel. No inbound port is open. Site-to-site traffic uses WireGuard / Tailscale.

### Linux hardening (public VPS)
nftables default deny with only the needed ports, fail2ban for SSH, unattended security upgrades.

### Automated upgrades with rollback
A systemd timer checks for new releases every day and only picks a release that is at least 14 days old. It checks sha256 and the config, restarts, then health-checks every port. On failure it rolls back automatically.

### Self-healing
A Python watchdog checks internet access every minute and watches the router's memory through its HTTP API. It restarts the router when needed, with a cool-down and an hourly limit, and writes a heartbeat log every hour.

### Container services
An AI news service runs in Docker Compose as a non-root user with strict file permissions. A systemd timer pulls upstream code, rebuilds, runs a smoke test, and rolls back to the previous image tag on failure, with a Discord alert.

### Firmware
I build OpenWrt firmware from source and upgrade the production router with a fixed process: backup → verify → dry run → upgrade → verify.

## What I learned

- Every change needs a way back, checked before the change.
- Automate the boring checks (version age, checksums, health) so that upgrades are safe to run unattended.
- Hidden fallbacks (like a second DNS) can hide a broken primary for a long time. Test each path on its own.
