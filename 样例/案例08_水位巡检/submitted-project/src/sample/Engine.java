package sample;

import java.util.StringJoiner;

final class Engine {
    static String execute(String[] args) {
        Request request = Request.parse(args);
        var output = new StringJoiner("\n");
        for (int index = 0; index < request.rows().size(); index++) {
            var reading = Request.reading(request.rows().get(index), index + 1);
            String result = reading.percent() >= 80 ? "WATCH" : "OK";
            output.add(result + " tank=" + reading.tank() + " percent=" + reading.percent());
        }
        return output.toString();
    }
}
