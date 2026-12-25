package dev.assistkeep.guard;

import java.util.Objects;

/** Pure rules. Neither the last package nor a provider allowlist is used as a default. */
final class Policy {
    static final String YO = "com.hihonor.magicvoice";
    static final String OPPO_WAKE = "speech_assist_power_wakeup";
    static final String BIND = "android.permission.BIND_VOICE_INTERACTION";
    enum State { OK, REPAIR, ADB, SELECT, UNSUPPORTED, UNKNOWN, PERMISSION, CHECK, VERIFY, REVIEW }

    static String family(String manufacturer) {
        if ("Xiaomi".equalsIgnoreCase(manufacturer) || "Redmi".equalsIgnoreCase(manufacturer)
                || "POCO".equalsIgnoreCase(manufacturer)) return "小米";
        if ("OPPO".equalsIgnoreCase(manufacturer)) return "OPPO";
        if ("vivo".equalsIgnoreCase(manufacturer) || "iQOO".equalsIgnoreCase(manufacturer)) return "vivo";
        return null;
    }

    static final class Snapshot {
        boolean supported, systemYoyo, disabled, verified, writable, unknown;
        String key, power, voice, target, selectedPackage, label, family, oppoWake;
        boolean colorKey;
        boolean canShow(boolean allowed) {
            return allowed && colorKey && "OPPO".equals(family) && !unknown && verified
                && "0".equals(oppoWake) && validTarget(target,selectedPackage)
                && target.equals(voice) && (power==null || "5".equals(power));
        }
        State state() {
            if (unknown) return State.UNKNOWN;
            if (family!=null) {
                if (!verified || !validTarget(target,selectedPackage)) return State.SELECT;
                if ("OPPO".equals(family) && (oppoWake!=null || colorKey)) return State.REVIEW;
                return "5".equals(power) && target.equals(voice) ? State.VERIFY : State.REVIEW;
            }
            if (!supported || !systemYoyo) return State.UNSUPPORTED;
            if (!verified || target == null || !validTarget(target,selectedPackage)) return State.SELECT;
            if (!one(key,"power","none") || !one(power,"4","5")) return State.CHECK;
            if (!disabled) return State.ADB;
            if ("none".equals(key) && "5".equals(power) && target.equals(voice)) return State.OK;
            return writable ? State.REPAIR : State.PERMISSION;
        }
        boolean samePlan(Snapshot other) {
            return state() == State.REPAIR && other.state() == State.REPAIR
                && Objects.equals(target,other.target) && Objects.equals(key,other.key)
                && Objects.equals(power,other.power) && Objects.equals(voice,other.voice);
        }
    }
    static boolean colorKey(String manufacturer,String model,int sdk) {
        return "OPPO".equalsIgnoreCase(manufacturer) && "PMX110".equals(model) && sdk==37;
    }
    static boolean validTarget(String name,String pkg) {
        return pkg!=null && !pkg.isEmpty() && !YO.equals(pkg) && name!=null
            && name.startsWith(pkg+"/") && name.length()>pkg.length()+1 && name.lastIndexOf('/')==pkg.length();
    }
    static boolean compatible(String target, String pkg, String component, boolean enabled,
                              boolean exported, String permission, boolean metadata) {
        return validTarget(target,pkg) && target.equals(component) && enabled && exported
            && BIND.equals(permission) && metadata;
    }
    static boolean supports(String manufacturer,String model,int sdk,boolean primary) {
        return primary && "HONOR".equalsIgnoreCase(manufacturer) && "BKQ-AN10".equals(model) && sdk==37;
    }
    private static boolean one(String v,String a,String b) {
        return v==null || a.equals(v) || b.equals(v);
    }
}
