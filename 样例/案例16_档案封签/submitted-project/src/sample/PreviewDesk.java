package sample;

import java.util.ArrayList;
import java.util.List;

final class PreviewDesk {
    record Receipt(String status, List<String> audit) {}
    private final SealBook book;

    PreviewDesk(SealBook book) {
        this.book = book;
    }

    Receipt preview(String id) {
        if (!id.matches("[A-Z][0-9]{1,3}")) {
            throw new IllegalArgumentException("编号须为大写字母加 1 到 3 位数字");
        }
        List<String> events = new ArrayList<>();
        var entry = book.entries().get(id);
        if (entry == null) {
            return new Receipt("NOT_FOUND", List.copyOf(events));
        }
        if (!entry.ready()) {
            return new Receipt("BLOCKED", List.copyOf(events));
        }
        events.add("PREVIEW:" + entry.id() + ":READY");
        return new Receipt("READY", List.copyOf(events));
    }
}
