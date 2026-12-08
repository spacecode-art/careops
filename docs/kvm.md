# Bonus: KVM virtual machine

## What I built
An Ubuntu 24.04 VM running under KVM on my Kali Linux laptop (8 CPUs, 23 GB RAM), managed with libvirt. I reach it over SSH with a key.

| Setting | Value | Why |
|---|---|---|
| Image | Ubuntu 24.04 cloud image (593 MiB), SHA-256 verified | Cloud images boot in seconds and are configured by cloud-init |
| Disk | 20 GiB qcow2 on top of the read-only base image | Copy-on-write: the base stays untouched and uses little space |
| CPU | 2 vCPUs, `host-passthrough` | Near-native speed, using the host CPU's features |
| Memory | 2 GiB | Enough for a headless server; the installer's 3 GiB advice is for desktop installs |
| Network | libvirt `default` NAT network, virtio card | The VM gets a private address, `192.168.122.170`, reachable from the host only |
| Config | cloud-init `seed.iso` with `user-data` and `meta-data` | Creates the `ubuntu` user with my public key and disables password SSH |

## Steps
1. Checked KVM support (`kvm-ok`: `/dev/kvm` exists) and installed QEMU/KVM and libvirt.
2. Started `libvirtd` and the `default` network, set to autostart.
3. Downloaded the cloud image and verified it with `sha256sum -c` (`OK`).
4. Created the 20 GiB overlay disk: `qemu-img create -f qcow2 -F qcow2 -b noble-base.img careops-kvm.qcow2 20G`.
5. Built the cloud-init seed: `cloud-localds seed.iso user-data meta-data`.
6. Created the VM with `virt-install` (2 vCPUs, 2048 MiB, virtio disk and network, `--import`).
7. Found the IP with `virsh domifaddr` and logged in: `ssh -i ~/.ssh/careops_kvm ubuntu@192.168.122.170`.
8. Set `PermitRootLogin no` by hand in `/etc/ssh/sshd_config.d/99-hardening.conf`.

## Evidence

**VM** (`ubuntu@careops-kvm`):
```text
nproc                 -> 2
free -h               -> Mem total 1.9Gi
df -h /               -> /dev/vda1 19G
lsb_release -ds       -> Ubuntu 24.04.5 LTS
systemd-detect-virt   -> kvm
cloud-init status     -> status: done
qemu-guest-agent      -> active
sshd -T               -> permitrootlogin no / passwordauthentication no
```

**Host** (`prime@kali`):
```text
lsmod | grep kvm      -> kvm_intel, kvm, irqbypass loaded
virsh dominfo         -> CPU(s) 2, Max memory 2097152 KiB, Security model apparmor
virsh domblklist      -> vda careops-kvm.qcow2, sda seed.iso
virsh domiflist       -> network default, model virtio
qemu-img info -U --backing-chain -> careops-kvm.qcow2 (20 GiB virtual, 1.54 GiB used)
                                    backing: noble-base.img (593 MiB)
virsh snapshot-list   -> before-docs (running)
```
Full command output is saved in the repo:
- [VM output](kvm-evidence/vm-evidence.txt) (run inside the VM)
- [Host output](kvm-evidence/host-evidence.txt) (run on the Kali host)

Both were captured on 8 Dec 2026. The VM log is in UTC and the host log is in EAT, so 08:26 UTC and 11:26 EAT are the same moment.

## Challenges
1. **`virsh` showed no networks and `libvirtd` was inactive.** I started `libvirtd`, set `LIBVIRT_DEFAULT_URI=qemu:///system`, then started the `default` network and enabled autostart.
2. **The VM dropped to an `(initramfs)` prompt.** The base image was only 95 MB, but the real file is 593 MB, so the download was incomplete. I deleted the VM and disk, resumed the download with `wget -c`, checked `sha256sum -c` (`OK`), recreated the disk, and the VM booted. The download took about 61 minutes on a slow connection.
3. **`cloud-localds` failed** because I had not yet created `user-data` and `meta-data`. I created both and rebuilt the seed.
4. **`qemu-img info` failed with a write-lock error** while the VM ran. I used `-U` (read-only, shared) instead of stopping the VM.

## Security notes
- SSH is key-only. Password login and root login are disabled.
- The VM is on a NAT network and has no public exposure.
- `ubuntu` has passwordless sudo, which I accept for a throwaway lab VM and would not use in production.
- AppArmor confines the VM's QEMU process (`virsh dominfo` shows an enforcing label).

## AI use and time

AI use is recorded in the [AI usage notes for this task](ai-usage.md#bonus-kvm), and time is recorded in the [KVM timeline entry](timeline.md#bonus-kvm-time).

## Seed files
The cloud-init files used for this VM are in `infra/kvm/seed/` (`user-data` with my public key, and `meta-data`).
