package sample;

import java.util.ArrayList;
import java.util.List;

final class Ventilation {
    enum State { OPEN, CLOSED }

    static String trace(State initial, RoomProfile profile, int[] readings) {
        List<String> trace = new ArrayList<>();
        State current = initial;
        for (int reading : readings) {
            if (reading < 0 || reading > 5000) {
                throw new IllegalArgumentException("二氧化碳读数须为 0 到 5000");
            }
            current = next(current, profile, reading);
            trace.add(current.name());
        }
        return String.join(",", trace);
    }

    private static State next(State current, RoomProfile profile, int reading) {
        if (reading >= profile.openingThreshold()) {
            return State.OPEN;
        }
        if (reading <= profile.closingThreshold()) {
            return State.CLOSED;
        }
        return current;
    }
}
