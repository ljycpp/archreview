package sample;

import java.util.List;

record Request(String raw, List<String> names, String cache) {
    static Request parse(String[] args) {
        if (args.length != 2) throw new IllegalArgumentException("需要展品名称和缓存凭据");
        List<String> names = List.of(args[0].split("\\|", -1));
        if (names.size() > 128) throw new IllegalArgumentException("展品不能超过 128 项");
        for (String name : names) {
            if (!name.matches("[\\p{L}\\p{N}-]{1,30}")) throw new IllegalArgumentException("展品名称无效");
        }
        return new Request(args[0], names, args[1]);
    }
}
