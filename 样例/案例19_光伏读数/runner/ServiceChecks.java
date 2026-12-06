package sample;

import java.util.List;

public final class ServiceChecks {
    public static void main(String[] args) {
        var readings = List.of(PowerReading.parse("10:ok"), PowerReading.parse("20:stale"),
                PowerReading.parse("30:stale"), PowerReading.parse("40:check"));
        var report = new MeterAudit().report(new MeterSource("live", readings));
        if (report.staleRejected() != 2 || report.checkRejected() != 1 || report.rejected() != 3) {
            throw new AssertionError(report);
        }
        System.out.println("stale=2 check=1 rejected=3");
    }
}
