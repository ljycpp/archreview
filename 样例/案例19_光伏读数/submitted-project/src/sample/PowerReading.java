package sample;

public record PowerReading(int watts, State state) {
    enum State { OK, STALE, CHECK }

    public PowerReading {
        if (watts < 0 || watts > 12000) {
            throw new IllegalArgumentException("功率须为 0 到 12000 瓦");
        }
    }

    static PowerReading parse(String input) {
        String[] fields = input.split(":", -1);
        if (fields.length != 2) {
            throw new IllegalArgumentException("读数格式须为 功率:状态");
        }
        return new PowerReading(parseWatts(fields[0]), switch (fields[1]) {
            case "ok" -> State.OK;
            case "stale" -> State.STALE;
            case "check" -> State.CHECK;
            default -> throw new IllegalArgumentException("状态须为 ok、stale 或 check");
        });
    }

    private static int parseWatts(String value) {
        try {
            return Integer.parseInt(value);
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("功率须为整数");
        }
    }
}
