package access;

import access.EligibilityPolicy.Group;
import checkout.CheckoutDesk;
import checkout.CheckoutResult;
import equipment.AssetRegistry;
import handoff.TurnoverChecklist;
import java.util.List;
import java.util.Optional;
import review.CheckoutReceipt;
import schedule.DeskHours;
import schedule.DeskHours.Session;
import schedule.MinuteBoard;

public final class Main {
    private static final String HELP = """
        Commands:
          demo
          checkout ASSET GROUP DAYS
          equipment ASSET
          hours SESSION
          handoff KIT HANDLING
          reference KIND CODE""";

    private Main() {
    }

    public static void main(String[] args) {
        System.exit(run(args));
    }

    private static int run(String[] args) {
        if (args.length == 0 || (args.length == 1 && args[0].equals("demo"))) {
            return checkout("EQ-001", "class", "3");
        }
        return switch (args[0]) {
            case "checkout" -> args.length == 4 ? checkout(args[1], args[2], args[3]) : usage();
            case "equipment" -> args.length == 2 ? equipment(args[1]) : usage();
            case "hours" -> args.length == 2 ? hours(args[1]) : usage();
            case "handoff" -> args.length == 3 ? handoff(args[1], args[2]) : usage();
            case "reference" -> args.length == 3 ? show(reference(args[1], args[2])) : usage();
            case "help" -> print(HELP, args.length == 1 ? 0 : 2);
            default -> usage();
        };
    }

    private static int checkout(String code, String groupName, String rawDays) {
        Optional<Group> group = EligibilityPolicy.readBorrowerGroup(groupName);
        if (group.isEmpty()) {
            return print("借用类别必须为 class、club 或 staff", 2);
        }
        if (!rawDays.matches("[0-9]+")) {
            return print("借用天数必须为 1 到 9 的整数", 2);
        }
        int days;
        try {
            days = Integer.parseInt(rawDays);
        } catch (NumberFormatException ex) {
            return print("借用天数必须为 1 到 9 的整数", 2);
        }
        if (days < 1 || days > 9) {
            return print("借用天数必须为 1 到 9 的整数", 2);
        }
        CheckoutResult result = new CheckoutDesk().registerCheckout(code, group.get(), days);
        CheckoutReceipt.printCopies(result).forEach(System.out::println);
        return result.status() == CheckoutResult.Status.CHECKED_OUT ? 0 : 2;
    }

    private static int equipment(String code) {
        return show(AssetRegistry.locateAsset(code).map(asset -> asset.code() + " | " + asset.name()
                + " @ " + asset.serviceDesk() + " | days<=" + asset.maxDays()
                + " | " + asset.access() + " | " + asset.condition()));
    }

    private static int hours(String code) {
        Optional<Session> match = DeskHours.findSession(code);
        if (match.isEmpty()) {
            return print("未找到服务时段", 2);
        }
        Session session = match.get();
        System.out.println(session.code() + " | " + session.serviceDesk() + " | " + session.day());
        MinuteBoard.displayMinuteRows(session).forEach(System.out::println);
        return 0;
    }

    private static int handoff(String kit, String handling) {
        Optional<List<String>> checklist = TurnoverChecklist.prepareHandoff(kit, handling);
        if (checklist.isEmpty()) {
            return print("套件清单或搬运说明编号无效", 2);
        }
        checklist.get().forEach(System.out::println);
        return 0;
    }

    private static Optional<String> reference(String kind, String code) {
        return switch (kind) {
            case "campus", "program" -> EligibilityPolicy.lookupAccessReference(kind, code);
            case "shelf", "care" -> AssetRegistry.lookupEquipmentReference(kind, code);
            case "rules", "return" -> CheckoutDesk.lookupCheckoutReference(kind, code);
            case "label", "review" -> CheckoutReceipt.readReviewReference(kind, code);
            case "calendar" -> DeskHours.readEventNote(code);
            default -> Optional.empty();
        };
    }

    private static int show(Optional<String> value) {
        return value.isPresent() ? print(value.get(), 0) : print("没有匹配的条目", 2);
    }

    private static int usage() {
        return print(HELP, 2);
    }

    private static int print(String value, int code) {
        System.out.println(value);
        return code;
    }
}
