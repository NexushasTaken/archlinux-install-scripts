#!/usr/bin/env bash

# The array to hold all tar arguments
args=()

# Helper function to append arguments
add() {
  args+=("$@")
}

OUT="/archlinux.tar"
OUT_BK="/archlinux-backup.tar"

# --- Core Tar Operation Options ---
# v: Verbose
# c: Create archive
# z: Gzip compress (for .tar.gz)
# p: Preserve permissions (same as --preserve-permissions)
# f: Specify filename (the next argument MUST be the filename)
add -v
add -c
if [[ "$1" = "-z" ]]; then
  add -z
  OUT="${OUT}.gz"
  OUT_BK="${OUT}.gz"
  shift
fi
add -p
add -f
add "$OUT"

# --- File Metadata/System Options ---
# Use these for the "all addition info" (extended attributes)
add --acls       # Preserve Access Control Lists
add --xattrs     # Preserve extended attributes (e.g., capability data)
add --selinux    # Preserve SELinux context
add --one-file-system # Crucial for system backups: stay on the root filesystem

# --- Exclusions ---
# Crucial for system backups: exclude virtual filesystems
add --exclude=/proc
add --exclude=/sys
add --exclude=/dev
add --exclude=/run
add --exclude=/tmp
add --exclude=/boot
add --exclude="$OUT"
add --exclude="$OUT_BK"

# --- Files to Archive ---
add /  # Archive the current directory (which should be '/' for a system backup)

if [[ -f "$OUT" ]]; then
  mv -f "$OUT" "$OUT_BK"
fi

# Execute the tar command
tar "${args[@]}"
