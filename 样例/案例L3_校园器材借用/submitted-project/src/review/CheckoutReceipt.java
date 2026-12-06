package review;

import checkout.CheckoutResult;
import java.util.List;
import java.util.Optional;

public final class CheckoutReceipt {
    private CheckoutReceipt() {
    }

    public static List<String> printCopies(CheckoutResult result) {
        String body = "asset=" + result.assetCode() + " days=" + result.days()
                + " status=" + result.status().name();
        return List.of("DESK " + body, "BORROWER " + body);
    }

    public static Optional<String> readReviewReference(String kind, String code) {
        return switch (kind) {
            case "label" -> ReceiptLabels.readReceiptLabel(code);
            case "review" -> SupervisorNotes.readSupervisorNote(code);
            default -> Optional.empty();
        };
    }
}
