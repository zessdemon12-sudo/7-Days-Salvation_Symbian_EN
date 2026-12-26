#!/bin/sh
# Hebdomad: Seven Vigils launcher (Maemo 5). No game data is shipped: res.spk from the player's own copy of
# the game goes to /home/user/MyDocs/HebdomadSevenVigils/ (also read from /home/user/MyDocs/SevenDays/).
# Log: /home/user/MyDocs/HebdomadSevenVigils/log.txt
DATA=/home/user/MyDocs/HebdomadSevenVigils
mkdir -p "$DATA"
if [ ! -f "$DATA/res.spk" ] && [ ! -f /home/user/MyDocs/SevenDays/res.spk ]; then
	dbus-send --type=method_call --dest=org.freedesktop.Notifications /org/freedesktop/Notifications \
		org.freedesktop.Notifications.SystemNoteInfoprint \
		string:"Hebdomad: Seven Vigils: copy res.spk from your own copy of the game to the HebdomadSevenVigils folder in the device memory"
	exit 1
fi
cd /opt/hebdomad
exec ./hebdomad "$@" > "$DATA/log.txt" 2>&1
