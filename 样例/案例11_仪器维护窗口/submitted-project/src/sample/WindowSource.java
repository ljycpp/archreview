package sample;

import java.util.List;
import java.util.Map;
import java.util.Set;

public final class WindowSource {
    private static final Map<String, List<String>> CURRENT = Map.of(
            "scope", List.of("09:00", "10:30"), "scale", List.of(), "mixer", List.of("13:30"));
    private static final Map<String, List<String>> LAST_PUBLISHED =
            Map.of("scope", List.of("08:30"));
    private final String mode;

    public WindowSource(String mode) {
        if (!Set.of("normal", "offline").contains(mode)) {
            throw new IllegalArgumentException("数据模式须为 normal 或 offline");
        }
        this.mode = mode;
    }

    public List<String> current(String instrument) {
        if (mode.equals("offline")) {
            throw new Offline();
        }
        return CURRENT.get(instrument);
    }

    public List<String> lastPublished(String instrument) {
        return LAST_PUBLISHED.get(instrument);
    }

    static final class Offline extends RuntimeException {}
}
