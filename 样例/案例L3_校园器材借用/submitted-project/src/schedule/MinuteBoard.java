package schedule;

import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import schedule.DeskHours.Session;

public final class MinuteBoard {
    private static final DateTimeFormatter CLOCK = DateTimeFormatter.ofPattern("HH:mm", Locale.ROOT);

    private MinuteBoard() {
    }

    public static List<String> displayMinuteRows(Session session) {
        List<String> rows = new ArrayList<>();
        for (LocalTime minute = session.start(); minute.isBefore(session.end()); minute = minute.plusMinutes(1)) {
            rows.add(minute.format(CLOCK) + " OPEN");
        }
        return List.copyOf(rows);
    }
}
