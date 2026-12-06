package sample.catalog;

import java.util.LinkedHashMap;
import java.util.Map;
import sample.transfer.MoveOrder;

public final class SectionLedger {
    private final Map<String, String> destinationByBook = new LinkedHashMap<>();

    public void place(MoveOrder order) throws SectionUnavailable {
        String section = order.section();
        if (section.equals("cold")) {
            throw new SectionUnavailable(section);
        }
        destinationByBook.put(order.bookId(), section);
    }

    public String currentSection(String bookId) {
        return destinationByBook.get(bookId);
    }

    public static final class SectionUnavailable extends Exception {
        public SectionUnavailable(String section) {
            super(section);
        }
    }
}
