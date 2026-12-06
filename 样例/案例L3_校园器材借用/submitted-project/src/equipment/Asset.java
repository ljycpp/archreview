package equipment;

public record Asset(String code, String name, String serviceDesk, int maxDays, Access access, Condition condition) {
    public enum Access {
        GENERAL, STAFF
    }

    public enum Condition {
        READY, MAINTENANCE
    }
}
