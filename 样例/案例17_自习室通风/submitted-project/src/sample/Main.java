package sample;

import java.util.Arrays;

public final class Main {
    public static void main(String[] args) {
        try {
            if (args.length < 3 || args.length > 34) {
                throw new IllegalArgumentException("用法：初始状态 档位 至少一个读数");
            }
            var initial = switch (args[0]) {
                case "OPEN" -> Ventilation.State.OPEN;
                case "CLOSED" -> Ventilation.State.CLOSED;
                default -> throw new IllegalArgumentException("初始状态须为 OPEN 或 CLOSED");
            };
            RoomProfile profile = RoomProfile.from(args[1]);
            int[] readings = Arrays.stream(args, 2, args.length).mapToInt(Integer::parseInt).toArray();
            System.out.println(Ventilation.trace(initial, profile, readings));
        } catch (NumberFormatException e) {
            System.err.println("二氧化碳读数须为整数");
            System.exit(2);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
