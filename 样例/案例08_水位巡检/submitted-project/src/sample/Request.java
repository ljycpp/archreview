package sample;

import java.util.List;

record Request(List<String> rows) {
    record Reading(String tank, int percent) {}

    static Request parse(String[] args) {
        if (args.length != 1) throw new IllegalArgumentException("需要水位清单");
        List<String> rows = List.of(args[0].split(",", -1));
        if (rows.size() > 120) throw new IllegalArgumentException("最多 120 条记录");
        return new Request(rows);
    }

    static Reading reading(String line, int number) {
        String[] fields = line.split(":", -1);
        if (fields.length != 2 || !fields[0].matches("[A-Z][A-Z0-9-]{0,15}")) {
            throw new IllegalArgumentException("第 " + number + " 条记录格式无效");
        }
        try {
            int level = Integer.parseInt(fields[1]);
            if (level < 0) throw new NumberFormatException();
            return new Reading(fields[0], level);
        } catch (NumberFormatException failure) {
            throw new IllegalArgumentException("第 " + number + " 条水位不在 0 到 100");
        }
    }
}
