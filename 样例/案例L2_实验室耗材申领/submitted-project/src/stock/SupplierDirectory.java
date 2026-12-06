package stock;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Supplier index for descriptions on stock receipts. */
public final class SupplierDirectory {
    private static final String DIRECTORY = """
        SUP-001|Estuary Supply / Filter discs; match the package identifier at the cart bay before closing the receipt.
        SUP-002|Calder Materials / Transfer bags; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-003|Lime House / Weigh boats; match the package identifier at the supply cabinet before closing the receipt.
        SUP-004|Cairn Packaging / Filter discs; match the package identifier at the cart bay before closing the receipt.
        SUP-005|Juniper Tools / Transfer bags; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-006|Finch & Field / Weigh boats; match the package identifier at the supply cabinet before closing the receipt.
        SUP-007|Hedgerow Scientific / Filter discs; match the package identifier at the cart bay before closing the receipt.
        SUP-008|New Wharf Goods / Transfer bags; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-009|Morrow Logistics / Weigh boats; match the package identifier at the supply cabinet before closing the receipt.
        SUP-010|Estuary Supply / Label rolls; match the package identifier at the cart bay before closing the receipt.
        SUP-011|Calder Materials / Storage jars; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-012|Lime House / Sample trays; match the package identifier at the supply cabinet before closing the receipt.
        SUP-013|Cairn Packaging / Label rolls; match the package identifier at the cart bay before closing the receipt.
        SUP-014|Juniper Tools / Storage jars; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-015|Finch & Field / Sample trays; match the package identifier at the supply cabinet before closing the receipt.
        SUP-016|Hedgerow Scientific / Label rolls; match the package identifier at the cart bay before closing the receipt.
        SUP-017|New Wharf Goods / Storage jars; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-018|Morrow Logistics / Sample trays; match the package identifier at the supply cabinet before closing the receipt.
        SUP-019|Estuary Supply / Foam inserts; match the package identifier at the cart bay before closing the receipt.
        SUP-020|Calder Materials / Slide sleeves; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-021|Lime House / Wipe packs; match the package identifier at the supply cabinet before closing the receipt.
        SUP-022|Cairn Packaging / Foam inserts; match the package identifier at the cart bay before closing the receipt.
        SUP-023|Juniper Tools / Slide sleeves; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-024|Finch & Field / Wipe packs; match the package identifier at the supply cabinet before closing the receipt.
        SUP-025|Hedgerow Scientific / Foam inserts; match the package identifier at the cart bay before closing the receipt.
        SUP-026|New Wharf Goods / Slide sleeves; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-027|Morrow Logistics / Wipe packs; match the package identifier at the supply cabinet before closing the receipt.
        SUP-028|Estuary Supply / Cotton swabs; match the package identifier at the cart bay before closing the receipt.
        SUP-029|Calder Materials / Marker sets; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-030|Lime House / Lens paper; match the package identifier at the supply cabinet before closing the receipt.
        SUP-031|Cairn Packaging / Cotton swabs; match the package identifier at the cart bay before closing the receipt.
        SUP-032|Juniper Tools / Marker sets; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-033|Finch & Field / Lens paper; match the package identifier at the supply cabinet before closing the receipt.
        SUP-034|Hedgerow Scientific / Cotton swabs; match the package identifier at the cart bay before closing the receipt.
        SUP-035|New Wharf Goods / Marker sets; match the package identifier at the sign-off shelf before closing the receipt.
        SUP-036|Morrow Logistics / Lens paper; match the package identifier at the supply cabinet before closing the receipt.
        SUP-037|Estuary Supply / Weigh boats; match the package identifier at the cart bay before closing the receipt.
        SUP-038|Calder Materials / Filter discs; match the package identifier at the balance station before closing the receipt.
        SUP-039|Lime House / Transfer bags; match the package identifier at the supply cabinet before closing the receipt.
        SUP-040|Cairn Packaging / Weigh boats; match the package identifier at the cart bay before closing the receipt.
        SUP-041|Juniper Tools / Filter discs; match the package identifier at the balance station before closing the receipt.
        SUP-042|Finch & Field / Transfer bags; match the package identifier at the supply cabinet before closing the receipt.
        SUP-043|Hedgerow Scientific / Weigh boats; match the package identifier at the cart bay before closing the receipt.
        SUP-044|New Wharf Goods / Filter discs; match the package identifier at the balance station before closing the receipt.
        SUP-045|Morrow Logistics / Transfer bags; match the package identifier at the supply cabinet before closing the receipt.
        SUP-046|Estuary Supply / Sample trays; match the package identifier at the cart bay before closing the receipt.
        SUP-047|Calder Materials / Label rolls; match the package identifier at the balance station before closing the receipt.
        SUP-048|Lime House / Storage jars; match the package identifier at the supply cabinet before closing the receipt.
        SUP-049|Cairn Packaging / Sample trays; match the package identifier at the cart bay before closing the receipt.
        SUP-050|Juniper Tools / Label rolls; match the package identifier at the balance station before closing the receipt.
        SUP-051|Finch & Field / Storage jars; match the package identifier at the supply cabinet before closing the receipt.
        SUP-052|Hedgerow Scientific / Sample trays; match the package identifier at the cart bay before closing the receipt.
        SUP-053|New Wharf Goods / Label rolls; match the package identifier at the balance station before closing the receipt.
        SUP-054|Morrow Logistics / Storage jars; match the package identifier at the supply cabinet before closing the receipt.
        SUP-055|Estuary Supply / Wipe packs; match the package identifier at the cart bay before closing the receipt.
        SUP-056|Calder Materials / Foam inserts; match the package identifier at the balance station before closing the receipt.
        SUP-057|Lime House / Slide sleeves; match the package identifier at the supply cabinet before closing the receipt.
        SUP-058|Cairn Packaging / Wipe packs; match the package identifier at the cart bay before closing the receipt.
        SUP-059|Juniper Tools / Foam inserts; match the package identifier at the balance station before closing the receipt.
        SUP-060|Finch & Field / Slide sleeves; match the package identifier at the supply cabinet before closing the receipt.
        SUP-061|Hedgerow Scientific / Wipe packs; match the package identifier at the cart bay before closing the receipt.
        """;
    private static final Map<String, String> BY_CODE = load();

    private SupplierDirectory() {
    }

    public static Optional<String> lookupSupplier(String code) {
        return Optional.ofNullable(BY_CODE.get(code));
    }

    private static Map<String, String> load() {
        Map<String, String> entries = new LinkedHashMap<>();
        for (String line : DIRECTORY.lines().toList()) {
            int separator = line.indexOf('|');
            String code = line.substring(0, separator);
            String description = line.substring(separator + 1);
            if (entries.putIfAbsent(code, description) != null) {
                throw new IllegalStateException("Duplicate directory code: " + code);
            }
        }
        return Map.copyOf(entries);
    }
}
