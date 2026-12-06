package sample;

import java.util.List;

public final class BookingDesk {
    private final List<Interval> occupied = List.of(new Interval(600, 630), new Interval(720, 750));

    static String planCode(String plan) {
        return switch (plan) {
            case "guest", "member" -> plan;
            default -> throw new IllegalArgumentException("计划须为 guest 或 member");
        };
    }

    public String check(String plan, Interval request) {
        int limit = "guest".equals(planCode(plan)) ? 30 : 60;
        if (request.minutes() > limit) {
            return "OVER_LIMIT";
        }
        return occupied.stream().anyMatch(request::overlaps) ? "OCCUPIED" : "AVAILABLE";
    }
}
