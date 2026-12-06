package approval;

import java.util.OptionalInt;

public record ApprovalResult(Decision decision, boolean noticeSent, OptionalInt stockAfter) {
    public enum Decision {
        APPROVED, ITEM_UNKNOWN, INSUFFICIENT_STOCK
    }
}
