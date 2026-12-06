package sample;

import java.util.List;

public final class MeterAudit {
    public record Report(int accepted, int rejected, int watts, String source) {}

    public Report report(MeterSource source) {
        return summarize(source.primary(), "primary");
    }

    private Report summarize(List<PowerReading> rows, String source) {
        int accepted = 0;
        int rejected = 0;
        int watts = 0;
        for (PowerReading reading : rows) {
            if (reading.state() == PowerReading.State.OK) {
                accepted++;
                watts += reading.watts();
            } else {
                rejected++;
            }
        }
        return new Report(accepted, rejected, watts, source);
    }
}
