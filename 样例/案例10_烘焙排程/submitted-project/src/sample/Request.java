package sample;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;

record Request(List<Job> jobs) {
    record Job(String id, int arrival, int warm, int cook) {}

    static Request parse(String[] args) {
        if (args.length != 1) throw new IllegalArgumentException("需要订单清单");
        String[] tokens = args[0].split(",", -1);
        if (tokens.length > 128) throw new IllegalArgumentException("最多 128 个订单");
        var jobs = new ArrayList<Job>();
        var names = new HashSet<String>();
        for (String token : tokens) {
            String[] fields = token.split(":", -1);
            if (fields.length != 4 || !fields[0].matches("[A-Z0-9-]{1,24}") || !names.add(fields[0])) {
                throw new IllegalArgumentException("订单编号或格式无效");
            }
            try {
                int arrival = Integer.parseInt(fields[1]);
                int warm = Integer.parseInt(fields[2]);
                int cook = Integer.parseInt(fields[3]);
                if (arrival < 0 || arrival > 100000 || warm < 1 || warm > 120 || cook < 1 || cook > 120) {
                    throw new NumberFormatException();
                }
                jobs.add(new Job(fields[0], arrival, warm, cook));
            } catch (NumberFormatException failure) {
                throw new IllegalArgumentException("时间超出允许范围");
            }
        }
        jobs.sort(Comparator.comparingInt(Job::arrival));
        return new Request(List.copyOf(jobs));
    }
}
