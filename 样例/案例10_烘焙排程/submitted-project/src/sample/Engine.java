package sample;

import java.util.ArrayList;
import java.util.List;
import java.util.StringJoiner;

final class Engine {
    record Planned(Request.Job job, int start, int baking, int end) {}
    record Timeline(List<Planned> plans, int idleSteps) {}

    static String execute(String[] args) {
        Timeline timeline = simulate(Request.parse(args));
        var output = new StringJoiner("\n");
        for (Planned row : timeline.plans()) {
            int preheat = row.end() - row.start();
            output.add("JOB " + row.job().id() + " start=" + row.start() + " bakeStart=" + row.baking()
                + " end=" + row.end() + " preheat=" + preheat);
        }
        return output.add("idleSteps=" + timeline.idleSteps()).toString();
    }

    static Timeline simulate(Request request) {
        int clock = 0;
        int idleSteps = 0;
        var plans = new ArrayList<Planned>();
        for (var job : request.jobs()) {
            while (clock < job.arrival()) {
                clock++;
                idleSteps++;
            }
            int baking = clock + job.warm();
            int end = baking + job.cook();
            plans.add(new Planned(job, clock, baking, end));
            clock = end;
        }
        return new Timeline(List.copyOf(plans), idleSteps);
    }
}
