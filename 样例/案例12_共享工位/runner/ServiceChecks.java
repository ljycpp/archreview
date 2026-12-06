package sample;

import java.util.List;

public final class ServiceChecks {
    public static void main(String[] args) {
        var desk = new BookingDesk(List.of(new Interval(100, 120)));
        expect(desk, new Interval(80, 100), "AVAILABLE");
        expect(desk, new Interval(99, 105), "OCCUPIED");
        expect(desk, new Interval(25, 70), "OVER_LIMIT");
        System.out.println("adjacent=AVAILABLE overlap=OCCUPIED long=OVER_LIMIT");
    }

    private static void expect(BookingDesk desk, Interval request, String expected) {
        String actual = desk.check("guest", request);
        if (!actual.equals(expected)) {
            throw new AssertionError(request + ": " + actual);
        }
    }
}
