package request;

import approval.ApprovalPolicy;
import approval.ApprovalResult;
import approval.RequestDecider;
import audit.AuditEntry;
import audit.AuditJournal;
import java.util.List;
import java.util.Optional;
import notice.NoticeGateway;
import reconcile.ReconciliationDesk;
import stock.Inventory;
import stock.QuantityParser;

public final class Main {
    private static final String HELP = """
        Commands:
          demo
          request REQ ITEM QUANTITY [--notice-failure]
          balance ITEM
          count MONTH ITEM
          closed REQ
          notice MESSAGE ROUTE
          reference KIND CODE""";

    private Main() {
    }

    public static void main(String[] args) {
        System.exit(run(args));
    }

    private static int run(String[] args) {
        if (args.length == 0 || (args.length == 1 && args[0].equals("demo"))) {
            return placeRequest("REQ-1001", "ITEM-001", "4", false);
        }
        return switch (args[0]) {
            case "help" -> print(HELP, args.length == 1 ? 0 : 2);
            case "request" -> requestCommand(args);
            case "balance" -> args.length == 2 ? printBalance(args[1]) : usage();
            case "count" -> args.length == 3 ? compareCount(args[1], args[2]) : usage();
            case "closed" -> args.length == 2 ? show(AuditJournal.findClosedEntry(args[1])
                    .map(AuditEntry::render)) : usage();
            case "notice" -> args.length == 3 ? show(NoticeGateway.previewDispatch(args[1], args[2])) : usage();
            case "reference" -> args.length == 3 ? show(reference(args[1], args[2])) : usage();
            default -> usage();
        };
    }

    private static int requestCommand(String[] args) {
        boolean failure = args.length == 5 && args[4].equals("--notice-failure");
        if (args.length != 4 && !failure) {
            return usage();
        }
        return placeRequest(args[1], args[2], args[3], failure);
    }

    private static int placeRequest(String id, String item, String rawQuantity, boolean simulateFailure) {
        MaterialRequest request;
        try {
            request = new MaterialRequest(id, item, QuantityParser.parseQuantity(rawQuantity));
        } catch (IllegalArgumentException ex) {
            return print("申领已拒绝: " + ex.getMessage(), 2);
        }
        Inventory inventory = Inventory.fromOpeningBalances();
        AuditJournal journal = new AuditJournal();
        NoticeGateway gateway = new NoticeGateway(simulateFailure);
        ApprovalResult result = new RequestDecider(inventory, journal, gateway).decide(request);
        List<AuditEntry> entries = journal.currentEntries();
        System.out.println("decision=" + result.decision() + " notice=" + (result.noticeSent() ? "sent" : "failed")
                + " auditRecords=" + entries.size()
                + " remaining=" + (result.stockAfter().isPresent() ? result.stockAfter().getAsInt() : "-"));
        gateway.outboxEntry().ifPresent(text -> System.out.println("outbox=" + text));
        for (AuditEntry entry : entries) {
            System.out.println("audit=" + entry.render());
        }
        return result.decision() == ApprovalResult.Decision.APPROVED ? 0 : 2;
    }

    private static int printBalance(String code) {
        return show(Inventory.fromOpeningBalances().findBalance(code).map(balance ->
                balance.code() + " | " + balance.item() + " @ " + balance.location()
                        + " | " + balance.onHand() + " " + balance.unit()));
    }

    private static int compareCount(String month, String itemCode) {
        return switch (month) {
            case "3" -> show(ReconciliationDesk.compareCount(3, itemCode));
            case "4" -> show(ReconciliationDesk.compareCount(4, itemCode));
            default -> print("月份必须为 3 或 4", 2);
        };
    }

    private static Optional<String> reference(String kind, String code) {
        return switch (kind) {
            case "unit" -> UnitDirectory.lookupIssueUnit(code);
            case "form" -> RequestGuide.lookupIssueInstructions(code);
            case "queue" -> ApprovalPolicy.readQueueGuide(code);
            case "retention" -> AuditJournal.lookupRetention(code);
            case "schedule", "monthly" -> ReconciliationDesk.reconcileReference(kind, code);
            case "supplier", "storage" -> Inventory.stockReference(kind, code);
            default -> Optional.empty();
        };
    }

    private static int show(Optional<String> value) {
        return value.isPresent() ? print(value.get(), 0) : print("没有匹配的记录", 2);
    }

    private static int usage() {
        return print(HELP, 2);
    }

    private static int print(String value, int status) {
        System.out.println(value);
        return status;
    }
}
