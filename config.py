# vi: tabstop=4 shiftwidth=4 softtabstop=4 expandtab
# ===== Config ======
PROFILES = {
    "vm": {
        "hostname": "vm",
        "username": "nexus",
        "drive": "/dev/vda",
        "boot_label": "EFI BOOT",
        "root_label": "archvm",
        "root_mount": "/mnt/vm"
    },
    "installer": {
        "hostname": "arch",
        "username": "installer",
        "drive": "/dev/vdb",
        "boot_label": "EFI BOOT",
        "root_label": "archinstall",
        "root_mount": "/mnt/installer"
    },
    "nexus": {
        "hostname": "nexos",
        "username": "nexus",
        "drive": "/dev/sda",
        "boot_label": "EFI BOOT",
        "root_label": "arch",
        "root_mount": "/mnt/arch"
    },
}

PROFILE = PROFILES["vm"]

LIVE_INSTALL = PROFILE["drive"].startswith("/dev/sd")
FORMAT_DRIVE = not LIVE_INSTALL
HOST_NAME = PROFILE["hostname"]
USER_NAME = PROFILE["username"]

DRIVE = PROFILE["drive"]
BOOT_LABEL = PROFILE["boot_label"]
ROOT_LABEL = PROFILE["root_label"]
ROOT_MOUNT = PROFILE["root_mount"]

REPO_NAME = "latest"
REPO_SERVER = "http://10.0.2.2:8000"

DEFAULT_PACKAGES = (
    "base", "base-devel", "linux-zen", "linux-firmware", "grub",
    "efibootmgr", "os-prober", "neovim", "networkmanager", "python",
    "git", "sudo", "pacman-contrib", "pacback", "man", "man-pages",
    "openssh", "arch-install-scripts", "ntfs-3g", "bash-completion",
)
