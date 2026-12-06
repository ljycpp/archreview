package sample;

import java.util.ArrayList;
import java.util.List;

record Request(String row, String bitmap) {
    static Request parse(String[] args) {
        if (args.length != 2) throw new IllegalArgumentException("需要排号和座位位图");
        if (args[1].isEmpty() || args[1].length() > 512 || !args[1].matches("[01]+")) {
            throw new IllegalArgumentException("座位位图须含 1 到 512 个 0 或 1");
        }
        return new Request(args[0], args[1]);
    }

    boolean knownRow() {
        return row.equals("A") || row.equals("B");
    }

    int target() {
        return row.equals("A") ? (bitmap.length() + 1) / 2 : 1;
    }

    List<Integer> freeSeats() {
        List<Integer> candidates = new ArrayList<>();
        for (int index = 0; index < bitmap.length(); index++) {
            if (bitmap.charAt(index) == '1') candidates.add(index + 1);
        }
        return candidates;
    }
}
