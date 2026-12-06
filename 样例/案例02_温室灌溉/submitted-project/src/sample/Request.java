package sample;

import java.util.Set;

record Request(String mode, int humidity) {
    private static final Set<String> MODES = Set.of("dry", "mild");

    static Request parse(String[] args) {
        if (args.length != 2) throw new IllegalArgumentException("需要模式 dry|mild 和湿度");
        if (!MODES.contains(args[0])) throw new IllegalArgumentException("未知温室模式");
        int humidity;
        try {
            humidity = Integer.parseInt(args[1]);
        } catch (NumberFormatException failure) {
            throw new IllegalArgumentException("湿度须为 0 到 100 的整数");
        }
        if (humidity < 0 || humidity > 100) throw new IllegalArgumentException("湿度须为 0 到 100 的整数");
        return new Request(args[0], humidity);
    }
}
