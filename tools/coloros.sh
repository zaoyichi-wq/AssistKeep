#!/system/bin/sh
# Optional PMX110 helper. Runs as the authorized ADB shell until stopped or rebooted.
# No input device access, network, log storage, root, boot registration or app selection.
set -f
umask 077
dir=/data/local/tmp/assistkeep-coloros
package=dev.assistkeep.guard
entry=dev.assistkeep.guard/.LongPressActivity
signal='PowerKey:onLongPress, underWaterCameraStatus = false'
cd "$dir" || exit 1
[ "$(id -u)" = 2000 ] && [ ! -L "$dir" ] && [ "$(stat -c '%u:%a' "$dir")" = 2000:700 ] || exit 1
for f in lock ready stop; do [ ! -L "$f" ] || exit 1; done
exec 9>>lock || exit 1

# The daemon alone owns the advisory lock. No PID from a file is ever signalled.
status() {
    if flock -n 0 <&9; then
        flock -u 0 <&9
        echo stopped
    elif [ -f ready ] && [ ! -f stop ]; then
        echo running
    else
        echo changing
    fi
}

cleanup() {
    trap - EXIT TERM INT HUP
    if [ -n "$reader" ]; then
        kill "$reader" 2>/dev/null
        wait "$reader" 2>/dev/null
    fi
    [ ! -f ready ] || unlink ready
    [ ! -f stop ] || unlink stop
}

is_supported() {
    [ "$(getprop ro.product.manufacturer)" = OPPO ] &&
    [ "$(getprop ro.product.model)" = PMX110 ] &&
    [ "$(getprop ro.build.version.sdk)" = 37 ] &&
    [ "$(getprop ro.build.version.oplusrom)" = V17.0.0 ] &&
    [ "$(am get-current-user)" = 0 ] &&
    [ "$(settings --user 0 get secure speech_assist_power_wakeup)" = 0 ]
}

# Input may use either the full or abbreviated component syntax.
full() {
    case "$1" in
        */.*) printf '%s/%s%s\n' "${1%%/*}" "${1%%/*}" "${1#*/}" ;;
        */*) printf '%s\n' "$1" ;;
    esac
}

can_show() {
    [ "$(am get-current-user)" = 0 ] || return 1
    dumpsys window policy | grep -Eq '^[[:space:]]*showing=false[[:space:]]*$' || return 1
    dumpsys power | grep -Eq '^[[:space:]]*mWakefulness=Awake[[:space:]]*$' || return 1
    [ "$(settings --user 0 get secure speech_assist_power_wakeup)" = 0 ] || return 1
    case "$(settings get global power_button_long_press)" in 5|null) ;; *) return 1 ;; esac
    role=$(cmd role get-role-holders --user 0 android.app.role.ASSISTANT)
    case "$role" in ""|*[!a-zA-Z0-9_.]*) return 1 ;; esac
    target=$(full "$(settings --user 0 get secure assistant)")
    [ "${target%%/*}" = "$role" ] && [ "$target" = "$(full "$(settings --user 0 get secure voice_interaction_service)")" ] || return 1
    # Verify the actual binding. A session has its own mBound following mShown.
    dumpsys voiceinteraction | awk -v target="$target" '
        $1 ~ /^mComponent=/ {
            name=substr($1,12); sub(/\/\./, "/" substr(name,1,index(name,"/")-1) ".", name)
            if (name==target) matches++
            components++
        }
        $1 ~ /^mShown=/ {session=1; if ($1!="mShown=false") visible=1}
        !session && $1 ~ /^mBound=/ {bindings++; if ($1=="mBound=true") bound=1}
        END {exit !(components==1 && matches==1 && bindings==1 && bound && !visible)}
    '
}

listen() {
    # mksh marks non-standard exec descriptors close-on-exec. Duplicate the
    # same file description onto stdin when passing it to the flock utility.
    flock -n 0 <&9 || exit 1
    reader=
    trap cleanup EXIT
    trap 'exit 0' TERM INT HUP
    [ ! -f ready ] || unlink ready
    [ ! -f stop ] || unlink stop
    is_supported || exit 1
    apk=$(pm path --user 0 "$package")
    case "$apk" in package:/data/app/*/base.apk) apk=${apk#package:} ;; *) exit 1 ;; esac
    [ -r "$apk" ] && [ "$(sha256sum "$apk" | cut -d' ' -f1)" = "$1" ] || exit 1
    server=$(pidof system_server)
    case "$server" in ""|*[!0-9]*) exit 1 ;; esac
    start=$(date '+%s.%3N')
    # Only accept this exact tag, event, UID and system_server PID, after startup.
    logcat -b system -v epoch -T "$start" --pid="$server" --uid=1000 \
        -s KEYLOG_SinglePowerKeyMonitor:V -e '^PowerKey:onLongPress, underWaterCameraStatus = false$' 9>&- 2>/dev/null |&
    reader=$!
    exec 3<&p || exit 1
    sleep 0.2
    kill -0 "$reader" 2>/dev/null || exit 1
    : >ready || exit 1
    last=
    while [ ! -f stop ] && [ -r "$apk" ] && kill -0 "$reader" 2>/dev/null; do
        # Block in memory. A short timeout also lets a stop request work with no presses.
        IFS=' ' read -r -t 3 stamp message <&3 || continue
        case "$message" in *"KEYLOG_SinglePowerKeyMonitor: $signal") ;; *) continue ;; esac
        case "$stamp" in
            [0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9].[0-9][0-9][0-9]) ;;
            *) continue ;;
        esac
        # Android mksh uses 32-bit arithmetic. Subtract seconds before converting.
        now=$(date '+%s.%3N')
        age=$(( (${now%.*} - ${stamp%.*})*1000 + 1${now#*.} - 1${stamp#*.} ))
        [ "$age" -ge 0 ] && [ "$age" -lt 1400 ] || continue
        if [ -n "$last" ]; then
            gap=$(( (${stamp%.*} - ${last%.*})*1000 + 1${stamp#*.} - 1${last#*.} ))
            [ "$gap" -ge 1400 ] || [ "$gap" -lt 0 ] || continue
        fi
        last=$stamp
        can_show || continue
        [ ! -f stop ] && [ -r "$apk" ] || break
        # Never pass a package name or other text from the event to the activity.
        am start --user 0 -n "$entry" >/dev/null 2>&1
    done
}

case "$1" in
    status) status ;;
    start)
        case "$2" in ""|*[!a-f0-9]*) exit 1 ;; esac
        [ "${#2}" = 64 ] || exit 1
        flock -n 0 <&9 || { status; exit; }
        [ ! -f ready ] || unlink ready
        flock -u 0 <&9
        setsid /system/bin/sh "$dir/relay.sh" listen "$2" 9>&- </dev/null >/dev/null 2>&1 &
        n=0
        while [ "$n" -lt 40 ]; do
            sleep 0.15
            # Do not contend with the child for the startup lock.
            [ -f ready ] && [ "$(status)" = running ] && break
            n=$((n+1))
        done
        status ;;
    stop)
        if [ "$(status)" != stopped ]; then
            : >stop || exit 1
            n=0
            while [ "$n" -lt 50 ] && [ "$(status)" != stopped ]; do
                sleep 0.15
                n=$((n+1))
            done
        fi
        status ;;
    listen) listen "$2" ;;
    *) exit 1 ;;
esac
