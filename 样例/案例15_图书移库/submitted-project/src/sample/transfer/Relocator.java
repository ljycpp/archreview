package sample.transfer;

import java.util.ArrayList;
import java.util.List;
import sample.catalog.SectionLedger;

public final class Relocator {
    private final SectionLedger ledger;

    public Relocator(SectionLedger ledger) {
        this.ledger = ledger;
    }

    public List<String> move(List<MoveOrder> orders) {
        List<String> results = new ArrayList<>();
        for (MoveOrder order : orders) {
            try {
                ledger.place(order);
                results.add(order.bookId() + " MOVED " + ledger.currentSection(order.bookId()));
            } catch (SectionLedger.SectionUnavailable e) {
                results.add(order.bookId() + " DEFERRED " + e.getMessage());
                break;
            }
        }
        return List.copyOf(results);
    }
}
