package sample;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;

public final class ServiceChecks {
    public static void main(String[] args) {
        var sunday = new Engine(Clock.fixed(Instant.parse("2026-01-04T08:00:00Z"), ZoneOffset.UTC));
        var monday = new Engine(Clock.fixed(Instant.parse("2026-01-05T08:00:00Z"), ZoneOffset.UTC));
        if (sunday.liters(new Request("dry", 39)) != 8 || monday.liters(new Request("dry", 39)) != 12
                || monday.liters(new Request("dry", 40)) != 0) throw new AssertionError("schedule boundary");
        System.out.println("fixed-date-boundaries: 8 12 0");
    }
}
