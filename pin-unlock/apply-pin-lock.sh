#!/bin/bash
# Let the GNOME lock screen accept the PIN in /etc/cinnamon-pin, but only when the user
# already has a running session (so the PIN cannot be used for a fresh login at the GDM screen).
# Run with: sudo bash apply-pin-lock.sh
# Revert:   sudo cp /etc/pam.d/gdm-password.bak-pin /etc/pam.d/gdm-password
set -e

PAM=/etc/pam.d/gdm-password
HELPER=/usr/local/sbin/pin-needs-session

test -r /etc/cinnamon-pin || { echo "ERROR: /etc/cinnamon-pin not found"; exit 1; }
test -f "$PAM" || { echo "ERROR: $PAM not found"; exit 1; }

# 1) helper: succeeds only if $PAM_USER already has an active/online user session
cat > "$HELPER" <<'EOF'
#!/bin/bash
[ -n "$PAM_USER" ] || exit 1
for s in $(loginctl list-sessions --no-legend | awk -v u="$PAM_USER" '$3==u{print $1}'); do
  [ "$(loginctl show-session "$s" -p Class --value)" = user ] || continue
  st=$(loginctl show-session "$s" -p State --value)
  if [ "$st" = active ] || [ "$st" = online ]; then exit 0; fi
done
exit 1
EOF
chown root:root "$HELPER"
chmod 755 "$HELPER"

# 2) check the helper before touching PAM
PAM_USER="$SUDO_USER" "$HELPER" && echo "helper: $SUDO_USER has a session -> allowed (expected)" || echo "helper: $SUDO_USER has NO session"
PAM_USER=nosuchuser "$HELPER" && echo "helper: WRONG - allowed an unknown user" || echo "helper: unknown user -> refused (expected)"

# 3) back up and edit the PAM file (only once)
[ -e "$PAM.bak-pin" ] || cp -a "$PAM" "$PAM.bak-pin"
if grep -q 'pin-needs-session' "$PAM"; then
  echo "PAM already contains the PIN lines - nothing to change"
else
  sed -i '/^@include common-auth/i auth    [success=ignore default=1]      pam_exec.so quiet /usr/local/sbin/pin-needs-session\nauth    sufficient      pam_pwdfile.so pwdfile=/etc/cinnamon-pin' "$PAM"
fi

echo "---- $PAM (auth part) ----"
grep -nE '^auth|^@include common-auth' "$PAM"
echo "---- done. Backup: $PAM.bak-pin ----"
