package sample;

import java.util.List;
import java.util.Set;

public final class Planner {
    private static final Set<String> INVENTORY = Set.of("scope", "scale", "mixer");
    private final WindowSource source;

    public Planner(WindowSource source) {
        this.source = source;
    }

    public String lookup(String instrument) {
        if (!INVENTORY.contains(instrument)) {
            throw new UnknownInstrument();
        }
        return format("实时", source.current(instrument));
    }

    private String format(String version, List<String> windows) {
        return windows.isEmpty() ? "空闲时段：无" : version + "空闲时段：" + String.join("、", windows);
    }

    static final class UnknownInstrument extends RuntimeException {}
}
