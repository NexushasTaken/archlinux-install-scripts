#!/bin/sh
# vi: noexpandtab
run_hook() {
	msg "Locating OverlayFS Devices"
	local boot_uuid='UUID=7679-06DC'
	local root_uuid='UUID=7884d725-4266-49a2-8d7a-e8e38f4e8775'
	local boot=$(findfs "$boot_uuid")
	local root=$(findfs "$root_uuid")

	[ -z "$boot" ] && die "ERROR: Device with $boot_uuid not found!"
	[ -z "$root" ] && die "ERROR: Device with $root_uuid not found!"

	msg "Mounting OverlayFS Devices"

	local boot_options='rw,relatime,fmask=0022,dmask=0022,codepage=437,iocharset=ascii,shortname=mixed,utf8,errors=remount-ro'
	local root_options='rw,relatime'

	# Mount the root
	mkdir -p /mnt/root
	mount -o "$root_options" "$root" /mnt/root

	msg "Creating Overlay Root"
	mkdir -p /mnt/root/overlay/{upper,work}
	mount -t overlay overlay -o \
		lowerdir=/mnt/root,upperdir=/mnt/root/overlay/upper,workdir=/mnt/root/overlay/work \
		/new_root || die "ERROR: Failed to mount OverlayFS!"

	msg "Mounting Physical Boot"
	mkdir -p /new_root/boot
	mount -o "$boot_options" "$boot" /new_root/boot
}
