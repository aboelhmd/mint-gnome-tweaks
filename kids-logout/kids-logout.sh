#!/bin/bash
# Logs the kids' accounts out whenever the admin's own session is in front of the user:
# the admin session is active (on screen) and not locked, i.e. just logged in or just unlocked.
# While a kid is the one using the PC, the admin session is not active, so the kid is left alone.
# Runs as root from a systemd timer. DRY_RUN=1 only prints what it would do.
KIDS="kid1 kid2"      # account names to log out: EDIT THIS
ADMIN="youradmin"    # your own account name: EDIT THIS

admin_in_front=0
admin_id=""
kid_sessions=()
for id in $(loginctl list-sessions --no-legend | awk '{print $1}'); do
    info=$(loginctl show-session "$id" -p Name -p Class -p State -p LockedHint 2>/dev/null) || continue
    name=$(sed -n 's/^Name=//p' <<<"$info")
    class=$(sed -n 's/^Class=//p' <<<"$info")
    state=$(sed -n 's/^State=//p' <<<"$info")
    locked=$(sed -n 's/^LockedHint=//p' <<<"$info")
    [ "$class" = "user" ] || continue
    [ "$state" = "closing" ] && continue
    if [ "$name" = "$ADMIN" ] && [ "$state" = "active" ] && [ "$locked" = "no" ]; then
        admin_in_front=1
        admin_id=$id
    fi
    case " $KIDS " in *" $name "*) kid_sessions+=("$id:$name") ;; esac
done

# Only act when the admin has been in front for two checks in a row (~10-20 s). Acting during the
# session switch itself made GDM start a new login screen on top of the admin's session.
STATE=/run/kids-logout.state
prev=$(cat "$STATE" 2>/dev/null)
echo "$admin_in_front" > "$STATE"
[ "$admin_in_front" = 1 ] && [ "$prev" = 1 ] || exit 0
for s in "${kid_sessions[@]}"; do
    echo "kids-logout: $ADMIN is active and unlocked, terminating session ${s%%:*} of ${s##*:}"
    [ -n "$DRY_RUN" ] || loginctl terminate-session "${s%%:*}"
done

# GDM starts a fresh login screen when a session ends and that screen can grab the display.
# Give the admin's session the screen back if that happens.
if [ -z "$DRY_RUN" ] && [ ${#kid_sessions[@]} -gt 0 ]; then
    for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
        sleep 1
        if [ "$(loginctl show-session "$admin_id" -p Active --value 2>/dev/null)" != "yes" ]; then
            echo "kids-logout: login screen took over, switching back to session $admin_id"
            loginctl activate "$admin_id"
        fi
    done
fi
