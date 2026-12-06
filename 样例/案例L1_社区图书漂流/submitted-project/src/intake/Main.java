package intake;

import catalog.BookCatalog;
import hold.HoldDesk;
import java.util.Optional;
import loan.LoanLedger;
import notice.NoticeBoard;
import report.LoanReport;
import report.LoanSummary;

public final class Main {
    private static final String HELP = """
        Commands:
          demo
          hold COPY
          loan-report COUNT [--rows]
          catalog COPY
          browse KIND CODE
          desk KIND CODE
          branch KIND CODE
          notice WORDING CHANNEL
          loans KIND CODE
          layout CODE""";

    private Main() {
    }

    public static void main(String[] args) {
        System.exit(run(args));
    }

    private static int run(String[] args) {
        String command = args.length == 0 ? "demo" : args[0];
        int count = Math.max(0, args.length - 1);
        return switch (command) {
            case "demo" -> count == 0 ? demo() : usage();
            case "help" -> count == 0 ? print(HELP, 0) : usage();
            case "hold" -> count == 1 ? hold(args[1]) : usage();
            case "loan-report" -> reportCommand(args, count);
            case "catalog" -> count == 1 ? catalogCopy(args[1]) : usage();
            case "browse" -> count == 2 ? show(BookCatalog.openDemoCatalog()
                    .browseReference(args[1], args[2])) : usage();
            case "desk" -> count == 2 ? show(openDesk().readDeskReference(args[1], args[2])) : usage();
            case "branch" -> count == 2 ? show(branchReference(args[1], args[2])) : usage();
            case "notice" -> count == 2 ? show(NoticeBoard.previewNotice(args[1], args[2])) : usage();
            case "loans" -> count == 2 ? show(LoanLedger.archiveReference(args[1], args[2])) : usage();
            case "layout" -> count == 1 ? show(new LoanReport().readLayout(args[1])) : usage();
            default -> usage();
        };
    }

    private static int demo() {
        publishReport(8, false);
        return hold("BK-0001");
    }

    private static HoldDesk openDesk() {
        return new HoldDesk(BookCatalog.openDemoCatalog());
    }

    private static int hold(String copyNumber) {
        HoldDesk.HoldResponse outcome = openDesk().requestHold(copyNumber);
        return print(outcome.message(), outcome.exitCode());
    }

    private static int reportCommand(String[] args, int count) {
        if (count < 1 || count > 2 || (count == 2 && !args[2].equals("--rows"))) {
            return usage();
        }
        int limit;
        try {
            limit = Integer.parseInt(args[1]);
        } catch (NumberFormatException ex) {
            return print("COUNT 必须为 1 到 220 的整数", 2);
        }
        if (limit < 1 || limit > 220) {
            return print("COUNT 必须为 1 到 220 的整数", 2);
        }
        return publishReport(limit, count == 2);
    }

    private static int publishReport(int limit, boolean printRows) {
        LoanReport.Result result = new LoanReport().summarizeLoans(LoanLedger.demoLoans(limit));
        if (printRows) {
            for (LoanSummary row : result.rows()) {
                System.out.println(row.printRow());
            }
        }
        return print("loans=" + limit + " readers=" + result.rows().size()
                + " edgeVisits=" + result.edgeVisits(), 0);
    }

    private static int catalogCopy(String number) {
        return show(BookCatalog.openDemoCatalog().findCopy(number)
                .map(copy -> copy.number() + " | " + copy.title() + " | " + copy.branch() + " | " + copy.state()));
    }

    private static Optional<String> branchReference(String kind, String code) {
        return switch (kind) {
            case "location" -> BranchDirectory.locateBranch(code);
            case "hours" -> OpeningHours.lookupOpeningHours(code);
            case "group" -> ReaderDirectory.findReaderGroup(code);
            default -> Optional.empty();
        };
    }

    private static int show(Optional<String> value) {
        return value.isPresent() ? print(value.get(), 0) : print("没有匹配的目录条目", 2);
    }

    private static int usage() {
        return print(HELP, 2);
    }

    private static int print(String message, int exitCode) {
        System.out.println(message);
        return exitCode;
    }
}
