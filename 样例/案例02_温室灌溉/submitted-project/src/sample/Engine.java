package sample;

import java.time.DayOfWeek;
import java.time.LocalDate;

final class Engine {
    static String execute(String[] args) {
        Request request = Request.parse(args);
        int liters = new Engine().liters(request);
        return "PLAN mode=" + request.mode() + " liters=" + liters;
    }

    int liters(Request request) {
        int threshold = switch (request.mode()) {
            case "dry" -> 40;
            case "mild" -> 30;
            default -> throw new IllegalArgumentException("未知温室模式");
        };
        if (request.humidity() >= threshold) return 0;
        DayOfWeek day = LocalDate.now().getDayOfWeek();
        return day == DayOfWeek.SATURDAY || day == DayOfWeek.SUNDAY ? 8 : 12;
    }
}
