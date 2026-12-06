package sample;

import java.util.StringJoiner;

final class Engine {
    static String execute(String[] args) {
        Request request = Request.parse(args);
        int stock = request.openingStock();
        if (!allowed(request)) return "FORBIDDEN stock=" + stock;
        var lines = new StringJoiner("\n");
        for (int requested : request.moves()) {
            boolean sufficient = requested <= stock;
            if (sufficient) stock -= requested;
            lines.add((sufficient ? "GRANTED" : "INSUFFICIENT") + " requested=" + requested + " stock=" + stock);
        }
        return lines.toString();
    }

    private static boolean allowed(Request request) {
        return request.role() == Request.Role.STEWARD || request.actor().equals(request.owner());
    }
}
