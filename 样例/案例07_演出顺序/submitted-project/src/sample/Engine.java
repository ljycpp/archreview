package sample;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.StringJoiner;

final class Engine {
    static String execute(String[] args) {
        var performances = new Engine().order(Request.parse(args));
        var lines = new StringJoiner("\n");
        for (int index = 0; index < performances.size(); index++) {
            var item = performances.get(index);
            lines.add("SLOT " + index + " " + item.team() + " score=" + item.score());
        }
        return lines.toString();
    }

    List<Request.Performance> order(Request request) {
        var performances = new ArrayList<>(request.performances());
        performances.sort(Comparator.comparingInt(Request.Performance::score).reversed());
        for (int start = 0; start < performances.size();) {
            int end = start + 1;
            while (end < performances.size() && performances.get(start).score() == performances.get(end).score()) end++;
            for (int index = end - 1; index > start; index--) {
                int swap = start + (int) (Math.random() * (index - start + 1));
                Collections.swap(performances, index, swap);
            }
            start = end;
        }
        return List.copyOf(performances);
    }
}
