package sample;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;

record Request(List<Performance> performances) {
    record Performance(String team, int score) {}

    static Request parse(String[] args) {
        if (args.length != 1) throw new IllegalArgumentException("需要出场队伍清单");
        String[] tokens = args[0].split(",", -1);
        if (tokens.length > 40) throw new IllegalArgumentException("最多 40 支队伍");
        var names = new HashSet<String>();
        var entries = new ArrayList<Performance>();
        for (String token : tokens) {
            String[] parts = token.split(":", -1);
            if (parts.length != 2 || !parts[0].matches("[\\p{L}\\p{N}-]{1,24}") || !names.add(parts[0])) {
                throw new IllegalArgumentException("队伍名称无效或重复");
            }
            try {
                int score = Integer.parseInt(parts[1]);
                if (score < 0 || score > 100) throw new NumberFormatException();
                entries.add(new Performance(parts[0], score));
            } catch (NumberFormatException failure) {
                throw new IllegalArgumentException("优先级须为 0 到 100 的整数");
            }
        }
        return new Request(List.copyOf(entries));
    }
}
