# ===== Config ======
HOST_NAME = "vm"
USER_NAME = "nexus"

DRIVE = "/dev/vda"
BOOT_LABEL = "LINUX BOOT"
ROOT_LABEL = "ArchLinux"
ROOT_MOUNT = "/mnt/arch"

REPO_NAME = "latest"
REPO_SERVER = "http://10.0.2.2:8000"

DEFAULT_PACKAGES = (
    "base", "base-devel", "linux-zen", "linux-firmware", "grub",
    "efibootmgr", "os-prober", "neovim", "networkmanager", "python",
    "git", "sudo", "pacman-contrib", "pacback", "man", "man-pages",
    "openssh", "arch-install-scripts", "ntfs-3g", "bash-completion",
)
