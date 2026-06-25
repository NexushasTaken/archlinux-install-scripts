#!/usr/bin/env python3
# vi: tabstop=4 shiftwidth=4 softtabstop=4 expandtab

import re
import tempfile
import argparse
from argparse import Namespace
from shlex import quote
import subprocess
import sys
import os
from pathlib import Path
import curses
from confobj import ConfObj
from extra import tries_prompts, last_choice_answer
from typing import Union
from config import BOOT_LABEL, DEFAULT_PACKAGES, DRIVE, HOST_NAME, REPO_NAME, REPO_SERVER, ROOT_LABEL, ROOT_MOUNT, USER_NAME, FORMAT_DRIVE, LIVE_INSTALL

BACKUP_FILE_SUFFIX = ".bk"
PAGER = os.environ.get("PAGER", "less")
SETUP_NAME = Path(__file__).resolve().parent
PRE_SETUP_PATH = str(SETUP_NAME)
POST_SETUP_PATH = ROOT_MOUNT + "/" + str(SETUP_NAME.name)

args: Namespace

# ----------------------------------------------------------------------------------
#  Logger & Helpers
# ----------------------------------------------------------------------------------


class Logger:

    def __init__(self):
        self.enabled = sys.stdout.isatty()
        self._init_colors()

    def _init_colors(self):
        if not self.enabled:
            self.BLUE = self.GREEN = self.RED = self.YELLOW = self.RESET = ""
            return
        try:
            curses.setupterm()
            self.WHITE = curses.tparm(curses.tigetstr("setaf"), 7).decode()
            self.CYAN = curses.tparm(curses.tigetstr("setaf"), 6).decode()
            self.MAGENTA = curses.tparm(curses.tigetstr("setaf"), 5).decode()
            self.BLUE = curses.tparm(curses.tigetstr("setaf"), 4).decode()
            self.GREEN = curses.tparm(curses.tigetstr("setaf"), 2).decode()
            self.YELLOW = curses.tparm(curses.tigetstr("setaf"), 3).decode()
            self.RED = curses.tparm(curses.tigetstr("setaf"), 1).decode()
            self.RESET = curses.tparm(curses.tigetstr("sgr0")).decode()
        except Exception:
            self.BLUE = self.GREEN = self.RED = self.YELLOW = self.RESET = ""

    def color(self, color: str, s):
        return color + str(s) + self.RESET

    def color_number(self, n: Union[int, float]):
        return self.color(self.YELLOW, n)

    # ===== Logging =====
    def echo(self, msg, file=None):
        print(f"{msg}", file=file)

    def info(self, msg):
        self.echo(f"{self.color(self.GREEN, '[INFO]')} {msg}")

    def success(self, msg):
        self.echo(f"{self.color(self.GREEN, '[OK  ]')} {msg}")

    def warn(self, msg):
        self.echo(f"{self.color(self.YELLOW, '[WARN]')} {msg}")

    def run(self, msg):
        if args.dry_run:
            self.echo(
                f"{self.color(self.YELLOW, '[DRY-RUN]')} {self.color(self.GREEN, 'RUN')}:  {msg}"
            )
        else:
            self.echo(f"{self.color(self.GREEN, '[RUN ]')} {msg}")

    def dry(self, msg):
        self.echo(f"{self.color(self.YELLOW, '[DRY ]')} {msg}")

    def error(self, msg, do_exit=False):
        self.echo(f"{self.color(self.RED, '[ERR ]')} {msg}", file=sys.stderr)
        if do_exit:
            exit(1)

    def ask(self, prompt: str, default=True, tries=1) -> bool:
        if args.dry_run:
            default = True
            tries = 4 if tries <= 0 else min(tries, 4)

        hint = "[Y/n]" if default else "[y/N]"

        print(f"{self.color(self.GREEN, '[ASK ]')} {prompt} {hint} ",
              end="",
              flush=True)
        if tries <= 0:
            tries = len(tries_prompts)

        stage = 0

        while True:
            if stage > 0:
                msg = tries_prompts[min(stage, len(tries_prompts) - 1)]
                progress = f"({self.color_number(stage)}/{self.color_number(len(tries_prompts))})"
                prefix = f"{self.color(self.GREEN, '[ASK ]')}"
                print(f"{prefix}{progress} {msg} {hint} ", end="", flush=True)

            res = sys.stdin.readline().strip().lower()

            # empty input → default
            if not res:
                res = "y" if default else "n"

            # explicit no → abort
            if res in ("n", "no", "false", "f"):
                return False

            # explicit yes → consume a try
            if res in ("y", "yes", "true", "t", "confirm", last_choice_answer):
                if stage == 1 and res == "confirm":
                    return True
                elif stage > 1 and res == last_choice_answer:
                    return True
                tries -= 1
                if tries <= 0:
                    return True
                stage += 1
                continue

            # invalid input → retry same stage
            self.error(f"Invalid answer: {res}")


log = Logger()

# ----------------------------------------------------------------------------------
#  Command execution
# ----------------------------------------------------------------------------------


def run(*cmd, check=True, ask=False, force=False):
    arguments = []
    for part in cmd:
        if isinstance(part, str):
            arguments.append(part)
        elif isinstance(part, (list, tuple)):
            arguments.extend(map(str, part))
        else:
            raise TypeError(f"Invalid command element: {part!r}")
    if args.force_sudo:
        arguments.insert(0, "sudo")

    cmd_str = " ".join(a for a in arguments)

    log.run(cmd_str)
    if args.dry_run and not force:
        return 0

    result = subprocess.run(arguments)
    if check and result.returncode != 0:
        log.error(f"Command failed ({result.returncode}): {cmd_str}",
                  do_exit=True)
        # raise subprocess.CalledProcessError(result.returncode, arguments)
    return result.returncode


def run_ask(*cmd, default=True, check=True):
    cmd_str = " ".join(quote(str(a)) for a in cmd)
    if not log.ask(f"Run this command? {cmd_str}", default):
        log.info("Skipped")
        return None
    return run(*cmd, check=check)


def run_bash(cmd: str, check=True, force=False):
    return run("bash", "-c", cmd, check=check, force=force)


def mkdir(path: str, check=True):
    return run("mkdir", "-vp", path, check=check)


def copy(*srcs, dst: str, recursive=False, check=True):
    arguments = ["cp"]

    if recursive:
        arguments.append("-vr")
    return run(*arguments, *srcs, dst, check=check)


# ----------------------------------------------------------------------------------
#  Helpers
# ----------------------------------------------------------------------------------


def review_file(prompt: str, file: str):
    if not log.ask(prompt, True):
        return
    run_bash(f"cat {quote(file)} | {PAGER}", force=True)


def review_content(prompt: str, content: str):
    if not log.ask(prompt, True):
        return
    with tempfile.NamedTemporaryFile(mode="w+", delete=False,
                                     encoding="utf-8") as tmp:
        tmp.write(content)
        tmp.flush()
        tmp_path = tmp.name
    try:
        run_bash(f"cat {quote(tmp_path)} | {PAGER}", force=True)
    finally:
        os.remove(tmp_path)


def backup_file(src: str):
    if not os.path.isfile(src):
        log.error(f"'{src}' is not a file")
        return
    dst = src + BACKUP_FILE_SUFFIX

    if os.path.isfile(dst):
        log.info(f"'{dst}' already exists, skipping backup")
        return
    copy(src, dst=dst)


def write_file(file: str, content: str, mode="overwrite"):
    path = Path(file)

    if args.dry_run:
        log.dry(f"write-file ({mode}): {file}")
    else:
        log.info(f"write-file ({mode}): {file}")

    review_content("Review the content?", content)

    if not args.dry_run:
        if not log.ask("Continue to write-file?"):
            log.info(f"Skipped: write-file ({mode}): {file}")
            return
        mkdir(str(path.parent))
        py_mode = "a" if mode in ("a", "append") else "w"
        with path.open(py_mode, encoding="utf-8") as f:
            f.write(content)


def sed(pattern: str,
        replacement: str,
        filename: str,
        backup_prefix=".bk") -> int:
    repl = rf"s/{pattern}/{replacement}/"
    if log.ask("Review the contents?"):
        run_bash(f"sed {quote(repl)} {filename} | {PAGER}", force=True)
        if not log.ask("Continue to sed?"):
            log.info(
                f"Skipped: sed -i{backup_prefix} {quote(repl)} {filename}")
            return
    run("sed", f"-i{backup_prefix}", repl, filename)


def read_file(file: str) -> str:
    path = Path(file)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


# ----------------------------------------------------------------------------------
#  Steps
# ----------------------------------------------------------------------------------


def setup_umount_partitions():
    run_bash(
        f'umount $(mount | grep {quote(DRIVE)} | cut -d" " -f1 | tac) 2>/dev/null || true'
    )


def setup_partitions(args):
    if not log.ask(f"Format the drive? ({DRIVE})", FORMAT_DRIVE, -1):
        return

    setup_umount_partitions()

    run("parted", DRIVE, "mklabel", "gpt")
    run("parted", DRIVE, "mkpart", "primary", "fat32", "1MiB", "1025MiB")
    run("parted", DRIVE, "set", "1", "boot", "on")
    run("mkfs.vfat", "-F", "32", f"{DRIVE}1")
    run("fatlabel", f"{DRIVE}1", BOOT_LABEL)

    run("parted", DRIVE, "mkpart", "primary", "ext4", "1025MiB", "100%")
    run("mkfs.ext4", "-F", f"{DRIVE}2")
    run("e2label", f"{DRIVE}2", ROOT_LABEL)

    run("mount", "--mkdir", f"{DRIVE}2", ROOT_MOUNT)
    run("mount", "--mkdir", f"{DRIVE}1", f"{ROOT_MOUNT}/boot")


def setup_pacman_defaults(conf: ConfObj):
    conf.set_key("options.SigLevel", "Never")
    conf.set_key("options.LocalFileSigLevel", "Never")
    conf.uncomment_key("options.Color")
    conf.uncomment_key("options.VerbosePkgLists")
    conf.uncomment_key("options.ParallelDownloads")
    conf.set_key("options.ParallelDownloads", 1)
    if not conf.has_key("options.ILoveCandy"):
        conf.insert_line("ILoveCandy",
                         conf.find_key_line("options", "ParallelDownloads"))

    if log.ask(f"Setup custom repository({REPO_NAME})?"):
        conf.add_section(REPO_NAME)
        conf.set_key("latest.SigLevel", "Never")
        conf.set_key("latest.Server", REPO_SERVER)


def setup_pacman(args):
    if not log.ask("Setup pacman configurations?", True):
        return

    backup_file("/etc/pacman.conf")

    conf = ConfObj("/etc/pacman.conf")

    if log.ask("Disable [core], [extra] and [multilib]?"):
        conf.comment_section("core")
        conf.comment_section("extra")
        conf.comment_section("multilib")

    conf.del_section("community")
    conf.uncomment_section("community-testing")
    conf.del_section("community-testing")

    setup_pacman_defaults(conf)

    conf.write(write_file)


def install_base(args):
    if log.ask("Create '/etc/vconsole.conf'?"):
        write_file(f"{ROOT_MOUNT}/etc/vconsole.conf", "KEYMAP=us\n")

    if log.ask("Install base?"):
        run("pacstrap", "-K", ROOT_MOUNT, *DEFAULT_PACKAGES)


def gen_fstab(args):
    fstab = Path(ROOT_MOUNT) / "etc/fstab"
    if log.ask("Run genfstab?", True):
        if fstab.exists() and fstab.read_text().count("\n") > 4:
            review_content("fstab seems populated, Review the file?",
                           str(fstab))
            if not log.ask("Continue to run genfstab?", False):
                return
        run_bash(f"genfstab -U {quote(ROOT_MOUNT)} >> {quote(str(fstab))}")


def finalize(args):
    copy(str(PRE_SETUP_PATH), dst=POST_SETUP_PATH, recursive=True)
    if args.post_install:
        run("arch-chroot", ROOT_MOUNT, "python", "/setup", "--post-install")
        setup_umount_partitions()


# ----------------------------------------------------------------------------------
#  Install Archlinux System
# ----------------------------------------------------------------------------------


def pre_install():
    # if not args.dry_run and read_file("/etc/hostname").strip() != "archiso":
    #     log.error("Pre-install must be perform inside archlinux live installation media.", do_exit=True)

    setup_partitions(args)
    setup_pacman(args)
    install_base(args)
    gen_fstab(args)
    finalize(args)


# ----------------------------------------------------------------------------------
#  Final setup (post-chroot)
# ----------------------------------------------------------------------------------


def post_install():
    if not args.dry_run and read_file("/etc/hostname").strip() != "":
        log.error("Post-install must be perform inside arch-chroot.",
                  do_exit=True)

    # Timezone and Localization
    run("ln", "-sf", "/usr/share/zoneinfo/Asia/Manila", "/etc/localtime")

    # Use sed for simple line uncommenting as in the bash script
    run_bash("sed -i '/^#en_US\\.UTF-8/ s/^#//' /etc/locale.gen")
    run(
        "locale-gen"
    )  # Adding locale-gen as it's usually required after editing locale.gen

    # Hostname
    write_file("/etc/hostname", HOST_NAME, mode="overwrite")

    # Hardware clock
    run("hwclock", "--systohc")

    # Enable ntp : systemd-timesyncd
    run("timedatectl", "set-ntp"
        "true")

    # Bootloader
    run("grub-install", "--target=x86_64-efi", "--efi-directory=/boot",
        "--bootloader-id=GRUB")
    run("grub-mkconfig", "-o", "/boot/grub/grub.cfg")

    # Pacman Configuration
    conf = ConfObj("/etc/pacman.conf")
    setup_pacman_defaults(conf)
    conf.write(write_file)

    # Restore Point
    run("pacback", "--create_rp", "0")

    # Services
    services = ["NetworkManager", "sshd"]
    run("systemctl", "enable", *services)

    # User Management
    if log.ask(f"Create user named {quote(USER_NAME)}"):
        run("useradd", "-mU", USER_NAME)

        log.info(f"Set '{USER_NAME}' password")
        run("passwd", USER_NAME)

        if log.ask(f"Make user named {quote(USER_NAME)} by sudo?"):
            run("usermod", "-aG", "wheel", USER_NAME)
            sed(r"^# \(%wheel ALL=(ALL:ALL) ALL\)$", r"\1", "/etc/sudoers")

    # TODO: add USER_NAME to wheel group
    # TODO: uncomment the wheel line in visudo

    log.info("Set 'root' password")
    run("passwd", "root")

    # Cleanup
    files_to_remove = [POST_SETUP_PATH]
    if log.ask(f"Remove {' '.join(files_to_remove)}?", True):
        # Using list to handle multiple files
        for f in files_to_remove:
            if os.path.exists(f):
                run("rm", "-vf", f)


try:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run",
                        action="store_true",
                        help="Print commands without executing")
    parser.add_argument("--force-sudo",
                        action="store_true",
                        help="Run commands as sudo")
    parser.add_argument("--pre-install",
                        action="store_true",
                        help="Install the archlinux system.")
    parser.add_argument("--post-install",
                        action="store_true",
                        help="Final setup after installing archlinux system.")
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.error("must be run as sudo")

    if not (args.pre_install or args.post_install):
        parser.error(
            "You must specify at least --pre-install or --post-install or both"
        )

    if args.pre_install:
        pre_install()
    elif args.post_install:
        post_install()
except KeyboardInterrupt:
    log.error("Aborted by user")
    sys.exit(1)
