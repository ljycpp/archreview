package approval;

import audit.AuditEntry;
import audit.AuditJournal;
import java.util.Optional;
import java.util.OptionalInt;
import notice.NoticeGateway;
import request.MaterialRequest;
import stock.Inventory;
import stock.Inventory.Balance;

public final class RequestDecider {
    private final Inventory inventory;
    private final AuditJournal journal;
    private final NoticeGateway gateway;

    public RequestDecider(Inventory inventory, AuditJournal journal, NoticeGateway gateway) {
        this.inventory = inventory;
        this.journal = journal;
        this.gateway = gateway;
    }

    public ApprovalResult decide(MaterialRequest request) {
        Optional<Balance> balance = inventory.findBalance(request.itemCode());
        ApprovalResult.Decision decision = ApprovalPolicy.review(balance, request.quantity());
        OptionalInt stockAfter = balance.isPresent() ? OptionalInt.of(balance.get().onHand()) : OptionalInt.empty();
        if (decision == ApprovalResult.Decision.APPROVED) {
            stockAfter = OptionalInt.of(inventory.issue(request.itemCode(), request.quantity()).onHand());
        }

        boolean sent = gateway.sendDecision(request.requestId(), decision.name());
        if (!sent) {
            return new ApprovalResult(decision, false, stockAfter);
        }
        journal.append(new AuditEntry(request.requestId(), request.itemCode(), request.quantity(), decision.name()));
        return new ApprovalResult(decision, true, stockAfter);
    }
}
