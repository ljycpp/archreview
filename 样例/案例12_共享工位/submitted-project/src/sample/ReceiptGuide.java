package sample;

public final class ReceiptGuide {
    private ReceiptGuide() {}

    public static int limit(String acceptedPlan) {
        return "guest".equals(acceptedPlan) ? 30 : 60;
    }
}
