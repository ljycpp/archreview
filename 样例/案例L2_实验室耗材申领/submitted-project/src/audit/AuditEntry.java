package audit;

public record AuditEntry(String requestId, String itemCode, int quantity, String decision) {
    public String render() {
        return requestId + " " + itemCode + " " + quantity + " " + decision;
    }
}
