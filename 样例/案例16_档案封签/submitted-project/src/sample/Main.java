package sample;

public final class Main {
    public static void main(String[] args) {
        try {
            if (args.length != 2) {
                throw new IllegalArgumentException("用法：preview 编号 或 summary 条数");
            }
            switch (args[0]) {
                case "preview" -> preview(args[1]);
                case "summary" -> summary(Integer.parseInt(args[1]));
                default -> throw new IllegalArgumentException("操作须为 preview 或 summary");
            }
        } catch (NumberFormatException e) {
            System.err.println("条数须为整数");
            System.exit(2);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }

    private static void preview(String id) {
        SealBook book = SealBook.demo();
        var result = new PreviewDesk(book).preview(id);
        System.out.println("status=" + result.status() + " audit=" + String.join(",", result.audit()));
    }

    private static void summary(int size) {
        var report = new SealSummary().count(SealBook.trainingBatch(size));
        System.out.printf("digital=%d paper=%d recordReads=%d%n", report.digital(),
                report.paper(), report.recordReads());
    }
}
