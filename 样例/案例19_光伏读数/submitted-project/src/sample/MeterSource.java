package sample;

import java.util.List;
import java.util.Set;

public final class MeterSource {
    private final String mode;
    private final List<PowerReading> rows;

    public MeterSource(String mode, List<PowerReading> rows) {
        if (!Set.of("live", "mirror", "unavailable").contains(mode)) {
            throw new IllegalArgumentException("读取模式须为 live、mirror 或 unavailable");
        }
        this.mode = mode;
        this.rows = List.copyOf(rows);
    }

    List<PowerReading> primary() {
        if (!mode.equals("live")) {
            throw new Unavailable();
        }
        return rows;
    }

    List<PowerReading> mirror() {
        if (mode.equals("unavailable")) {
            throw new Unavailable();
        }
        return rows;
    }

    static final class Unavailable extends RuntimeException {}
}
