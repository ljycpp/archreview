package hold;

import catalog.BookCatalog;
import catalog.BookCatalog.Copy;
import catalog.BookCatalog.ShelfState;
import java.util.Optional;

public final class HoldDesk {
    public record HoldResponse(int exitCode, String message) {
    }

    private final BookCatalog catalog;

    public HoldDesk(BookCatalog catalog) {
        this.catalog = catalog;
    }

    public HoldResponse requestHold(String copyNumber) {
        Optional<Copy> copy = catalog.findCopy(copyNumber);
        if (copy.isEmpty() || copy.get().state() != ShelfState.AVAILABLE) {
            return new HoldResponse(0, "没有可借副本: " + copyNumber);
        }
        return new HoldResponse(0, "已受理预约: " + copy.get().number() + " @ " + copy.get().branch());
    }

    public Optional<String> readDeskReference(String category, String code) {
        return switch (category) {
            case "policy" -> HoldPolicy.lookupHoldPolicy(code);
            case "window" -> PickupWindow.findPickupWindow(code);
            default -> Optional.empty();
        };
    }
}
