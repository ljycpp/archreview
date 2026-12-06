package sample.transfer;

import java.util.Set;

public record MoveOrder(String bookId, String section) {
    public MoveOrder {
        if (!bookId.matches("[A-Z][0-9]{1,3}")) {
            throw new IllegalArgumentException("图书编号须为大写字母加 1 到 3 位数字");
        }
        if (!Set.of("open", "reserve", "cold").contains(section)) {
            throw new IllegalArgumentException("书区须为 open、reserve 或 cold");
        }
    }

    public static MoveOrder parse(String value) {
        String[] fields = value.split(":", -1);
        if (fields.length != 2) {
            throw new IllegalArgumentException("调拨格式须为 编号:书区");
        }
        return new MoveOrder(fields[0], fields[1]);
    }
}
