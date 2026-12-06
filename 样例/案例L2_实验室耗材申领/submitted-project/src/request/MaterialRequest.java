package request;

public record MaterialRequest(String requestId, String itemCode, int quantity) {
    public MaterialRequest {
        if (!requestId.matches("REQ-[0-9]{4}") || !itemCode.matches("ITEM-[0-9]{3}")) {
            throw new IllegalArgumentException("申领编号或物料编号格式无效");
        }
    }
}
