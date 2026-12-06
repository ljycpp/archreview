package stock;

public final class QuantityParser {
    private QuantityParser() {
    }

    public static int parseQuantity(String raw) {
        if (!raw.matches("-?[0-9]+")) {
            throw new IllegalArgumentException("数量必须为正整数");
        }
        int quantity;
        try {
            quantity = Integer.parseInt(raw);
        } catch (NumberFormatException ex) {
            throw new IllegalArgumentException("数量超出整数范围", ex);
        }
        if (quantity < 0) {
            throw new IllegalArgumentException("数量必须为正整数");
        }
        return quantity;
    }
}
