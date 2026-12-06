package sample;

import java.util.ArrayList;
import java.util.List;

record Request(String actor, String owner, Role role, int openingStock, List<Integer> moves) {
    enum Role { MEMBER, STEWARD }

    static Request parse(String[] args) {
        if (args.length != 5) throw new IllegalArgumentException("需要领取人、负责人、角色、库存和申请序列");
        if (!args[0].matches("[A-Za-z0-9-]{1,24}") || !args[1].matches("[A-Za-z0-9-]{1,24}")) {
            throw new IllegalArgumentException("人员编号无效");
        }
        Role role = switch (args[2]) {
            case "member" -> Role.MEMBER;
            case "steward" -> Role.STEWARD;
            default -> throw new IllegalArgumentException("角色无效");
        };
        int stock = number(args[3], 0);
        List<Integer> moves = new ArrayList<>();
        for (String part : args[4].split(",", -1)) moves.add(number(part, 1));
        return new Request(args[0], args[1], role, stock, List.copyOf(moves));
    }

    private static int number(String raw, int minimum) {
        try {
            int number = Integer.parseInt(raw);
            if (number >= minimum && number <= 10000) return number;
        } catch (NumberFormatException ignored) {
            // Invalid representations share the same range message.
        }
        throw new IllegalArgumentException("物资数量不在允许范围");
    }
}
