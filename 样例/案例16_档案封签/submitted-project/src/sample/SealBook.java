package sample;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.IntStream;

record SealBook(Map<String, Entry> entries) {
    enum Kind { DIGITAL, PAPER }
    record Entry(String id, Kind kind, boolean ready) {}

    static SealBook demo() {
        Map<String, Entry> entries = new LinkedHashMap<>();
        entries.put("D1", new Entry("D1", Kind.DIGITAL, true));
        entries.put("P1", new Entry("P1", Kind.PAPER, false));
        return new SealBook(Map.copyOf(entries));
    }

    static List<Entry> trainingBatch(int size) {
        if (size < 0 || size > 512) {
            throw new IllegalArgumentException("条数须为 0 到 512");
        }
        return IntStream.range(0, size)
                .mapToObj(i -> new Entry("S" + i, i % 2 == 0 ? Kind.DIGITAL : Kind.PAPER, true))
                .toList();
    }
}
