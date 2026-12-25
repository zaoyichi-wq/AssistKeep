#!/system/bin/sh
# Only fixed actions from the Shizuku UserService.
set -f
umask 077
finish() { echo "AK_RESULT_$1"; exit 0; }
app=dev.assistkeep.guard
yo=com.hihonor.magicvoice
wake=speech_assist_power_wakeup
op=$1
target=$2
[ "$(id -u)" = 2000 ] && [ "$(am get-current-user)" = 0 ] || finish DENIED
[ "$(getprop ro.build.version.sdk)" = 37 ] || finish DEVICE
case "$(getprop ro.product.manufacturer):$(getprop ro.product.model)" in
    HONOR:BKQ-AN10) family=honor ;;
    OPPO:PMX110)
        [ "$(getprop ro.build.version.oplusrom)" = V17.0.0 ] || finish DEVICE
        pm list packages -s --user 0 com.heytap.speechassist | grep -Fxq 'package:com.heytap.speechassist' || finish DEVICE
        family=oppo ;;
    *) finish DEVICE ;;
esac
# Status must never create the relay directory, a lock file or a backup.
dir=/data/local/tmp/assistkeep-coloros
if [ "$op" = status ]; then
    [ "$family" = oppo ] || finish DEVICE
    [ ! -L "$dir" ] || finish DENIED
    [ -e "$dir" ] || finish IDLE
    [ "$(stat -c '%u:%a' "$dir")" = 2000:700 ] && cd "$dir" || finish DENIED
    for f in mobile lock ready stop relay.sh; do [ ! -L "$f" ] || finish DENIED; done
    if [ -f mobile ]; then
        case "$(cat mobile)" in 0|1) ;; *) finish OTHER ;; esac
        [ "$(sha256sum relay.sh | cut -d' ' -f1)" = RELAY_SHA256 ] || finish OTHER
    fi
    if [ ! -e lock ] || flock -n -s 0 <lock; then
        [ ! -e mobile ] || finish SAVED
        finish IDLE
    fi
    [ -f ready ] && [ ! -f stop ] || finish BUSY
    [ -f mobile ] || finish DESKTOP
    finish RUNNING
fi
[ "$op" != check ] || finish READY
get() { settings --user 0 get "$1" "$2"; }
full() {
    case "$1" in
        */.*) printf '%s/%s%s\n' "${1%%/*}" "${1%%/*}" "${1#*/}" ;;
        */*) printf '%s\n' "$1" ;;
    esac
}
same() {
    [ "$(am get-current-user)" = 0 ] &&
    [ "$(cmd role get-role-holders --user 0 android.app.role.ASSISTANT)" = "${target%%/*}" ] &&
    [ "$(full "$(get secure assistant)")" = "$target" ]
}
put() {
    same && [ "$(get "$1" "$2")" = "$3" ] || finish CHANGED
    [ "$3" = "$4" ] || settings --user 0 put "$1" "$2" "$4" || finish DENIED
    [ "$(get "$1" "$2")" = "$4" ] || finish DENIED
}
if [ "$op" != stop ]; then
    case "$family:$op" in honor:disable|honor:fix|honor:grant|oppo:start_on|oppo:start_off) ;; *) finish DENIED ;; esac
    same || finish CHANGED
    power=$(get global power_button_long_press)
    voice=$(get secure voice_interaction_service)
fi
if [ "$family" = honor ]; then
    [ "$op" != stop ] || finish DEVICE
    pm list packages -s --user 0 "$yo" | grep -Fxq "package:$yo" || finish DEVICE
    # Updated system apps also list their factory copy under Hidden system packages.
    enabled() {
        dumpsys package "$yo" | awk -v pkg="$yo" '
            /^[^[:space:]]/ { section=($0=="Packages:"); active=0 }
            section && $1=="Package" { active=($2=="[" pkg "]") }
            active && $1=="User" && $2=="0:" && / installed=true / {
                for (i=3;i<=NF;i++) if ($i ~ /^enabled=[0-9]+$/) print substr($i,9)
            }'
    }
    key=$(get secure invoke_hivoice_keypress_type)
    case "$key" in none|power|null) ;; *) finish CHANGED ;; esac
    case "$power" in 4|5|null) ;; *) finish CHANGED ;; esac
    case "$(enabled)" in
        3) ;;
        0|1) [ "$op" = disable ] && same || finish CHANGED
             pm disable-user --user 0 "$yo" >/dev/null || finish DENIED ;;
        *) finish CHANGED ;;
    esac
    [ "$(enabled)" = 3 ] || finish DENIED
    if [ "$op" = grant ]; then
        [ "$key" = none ] && [ "$power" = 5 ] && [ "$(full "$voice")" = "$target" ] && same || finish CHANGED
        pm grant --user 0 "$app" android.permission.WRITE_SECURE_SETTINGS || finish DENIED
        finish GRANTED
    fi
    put secure invoke_hivoice_keypress_type "$key" none
    put global power_button_long_press "$power" 5
    if [ "$(full "$voice")" != "$target" ]; then
        put secure voice_interaction_service "$voice" "$target"
    fi
    same || finish CHANGED
    finish HONOR
fi
# Keep a separate record for mobile starts. Never take over a desktop session.
[ "$op" != stop ] || [ -f "$dir/mobile" ] || finish OTHER
[ -e "$dir" ] || mkdir -m 700 "$dir" || finish DENIED
[ ! -L "$dir" ] && [ "$(stat -c '%u:%a' "$dir")" = 2000:700 ] && cd "$dir" || finish DENIED
for f in mobile lock ready stop relay.sh; do [ ! -L "$f" ] || finish DENIED; done
digest=RELAY_SHA256
verified() { [ "$(sha256sum relay.sh | cut -d' ' -f1)" = "$digest" ]; }
relay() { verified && /system/bin/sh "$dir/relay.sh" "$@"; }
if [ -e mobile ]; then
    before=$(cat mobile)
    case "$before" in 0|1) ;; *) finish CHANGED ;; esac
    verified || finish CHANGED
elif [ "$op" = stop ]; then
    finish OTHER
fi
restore() {
    [ "$(relay stop)" = stopped ] && [ "$(am get-current-user)" = 0 ] || finish DENIED
    case "$(get secure "$wake")" in
        0) settings --user 0 put secure "$wake" "$before" || finish DENIED ;;
        1) [ "$before" = 1 ] || finish CHANGED ;;
        *) finish CHANGED ;;
    esac
    [ "$(get secure "$wake")" = "$before" ] || finish DENIED
    unlink mobile || finish DENIED
}
if [ "$op" = stop ]; then restore; finish STOPPED; fi
case "$power" in 5|null) ;; *) finish CHANGED ;; esac
[ "$(full "$voice")" = "$target" ] || finish CHANGED
current=$(get secure "$wake")
case "$op:$current" in start_on:1|start_off:0) ;; *) finish CHANGED ;; esac
apk=$(pm path --user 0 "$app")
case "$apk" in package:/data/app/*/base.apk) apk=${apk#package:} ;; *) finish DENIED ;; esac
hash=$(sha256sum "$apk" | cut -d' ' -f1)
[ "${#hash}" = 64 ] || finish DENIED
if [ ! -e relay.sh ]; then
    (set -C; cat > relay.sh <<'ASSISTKEEP_RELAY'
# INSERT_RELAY
ASSISTKEEP_RELAY
    ) || finish DENIED
fi
verified || finish OTHER
case "$(relay status)" in
    stopped) ;;
    running) [ -e mobile ] && [ "$current" = 0 ] && finish OPPO; finish OTHER ;;
    *) finish OTHER ;;
esac
if [ ! -e mobile ]; then
    before=$current
    (set -C; echo "$before" > mobile) || finish DENIED
fi
put secure "$wake" "$current" 0
if same && [ "$(relay start "$hash")" = running ]; then finish OPPO; fi
restore
finish FAILED
