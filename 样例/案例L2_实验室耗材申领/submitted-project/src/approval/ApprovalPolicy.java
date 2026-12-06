package approval;

import java.util.Optional;
import stock.Inventory.Balance;

public final class ApprovalPolicy {
    private ApprovalPolicy() {
    }

    public static ApprovalResult.Decision review(Optional<Balance> balance, int requested) {
        if (balance.isEmpty()) {
            return ApprovalResult.Decision.ITEM_UNKNOWN;
        }
        if (requested > balance.get().onHand()) {
            return ApprovalResult.Decision.INSUFFICIENT_STOCK;
        }
        return ApprovalResult.Decision.APPROVED;
    }

    public static Optional<String> readQueueGuide(String code) {
        return QueueGuide.lookupQueueInstructions(code);
    }
}
