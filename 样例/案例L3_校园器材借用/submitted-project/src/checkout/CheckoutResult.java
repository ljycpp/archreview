package checkout;

public record CheckoutResult(Status status, String assetCode, int days) {
    public enum Status {
        CHECKED_OUT, UNKNOWN_ASSET, IN_MAINTENANCE, ALREADY_CHECKED_OUT, STAFF_ONLY, INVALID_TERM
    }
}
