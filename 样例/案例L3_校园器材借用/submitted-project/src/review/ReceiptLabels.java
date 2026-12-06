package review;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Filing labels for checkout receipts. */
public final class ReceiptLabels {
    private static final String DIRECTORY = """
        LBL-001|desk copy / Cedar Studio: mark the identifier and term before filing for course groups.
        LBL-002|checkout envelope / Union Hall: mark the identifier and term before filing for workshop staff.
        LBL-003|borrower slip / Design Lab: mark the identifier and term before filing for event stewards.
        LBL-004|workshop log / Hillside Center: mark the identifier and term before filing for studio monitors.
        LBL-005|event folder / Union Hall: mark the identifier and term before filing for workshop staff.
        LBL-006|handover packet / Field House: mark the identifier and term before filing for event stewards.
        LBL-007|shift ledger / Hillside Center: mark the identifier and term before filing for studio monitors.
        LBL-008|desk copy / Union Hall: mark the identifier and term before filing for workshop staff.
        LBL-009|checkout envelope / Field House: mark the identifier and term before filing for event stewards.
        LBL-010|borrower slip / Hillside Center: mark the identifier and term before filing for studio monitors.
        LBL-011|workshop log / North Gym: mark the identifier and term before filing for workshop staff.
        LBL-012|event folder / Field House: mark the identifier and term before filing for event stewards.
        LBL-013|handover packet / Orchard Annex: mark the identifier and term before filing for studio monitors.
        LBL-014|shift ledger / North Gym: mark the identifier and term before filing for workshop staff.
        LBL-015|desk copy / Field House: mark the identifier and term before filing for event stewards.
        LBL-016|checkout envelope / Orchard Annex: mark the identifier and term before filing for studio monitors.
        LBL-017|borrower slip / North Gym: mark the identifier and term before filing for workshop staff.
        LBL-018|workshop log / Maple Library: mark the identifier and term before filing for event stewards.
        LBL-019|event folder / Orchard Annex: mark the identifier and term before filing for studio monitors.
        LBL-020|handover packet / Science East: mark the identifier and term before filing for workshop staff.
        LBL-021|shift ledger / Maple Library: mark the identifier and term before filing for event stewards.
        LBL-022|desk copy / Orchard Annex: mark the identifier and term before filing for studio monitors.
        LBL-023|checkout envelope / Science East: mark the identifier and term before filing for workshop staff.
        LBL-024|borrower slip / Maple Library: mark the identifier and term before filing for event stewards.
        LBL-025|workshop log / South Court: mark the identifier and term before filing for studio monitors.
        LBL-026|event folder / Science East: mark the identifier and term before filing for workshop staff.
        LBL-027|handover packet / Arts Loft: mark the identifier and term before filing for event stewards.
        LBL-028|shift ledger / South Court: mark the identifier and term before filing for studio monitors.
        LBL-029|desk copy / Science East: mark the identifier and term before filing for workshop staff.
        LBL-030|checkout envelope / Arts Loft: mark the identifier and term before filing for event stewards.
        LBL-031|borrower slip / South Court: mark the identifier and term before filing for studio monitors.
        LBL-032|workshop log / Cedar Studio: mark the identifier and term before filing for workshop staff.
        LBL-033|event folder / Arts Loft: mark the identifier and term before filing for event stewards.
        LBL-034|handover packet / Design Lab: mark the identifier and term before filing for studio monitors.
        LBL-035|shift ledger / Cedar Studio: mark the identifier and term before filing for workshop staff.
        LBL-036|desk copy / Arts Loft: mark the identifier and term before filing for event stewards.
        LBL-037|checkout envelope / Design Lab: mark the identifier and term before filing for studio monitors.
        LBL-038|borrower slip / Cedar Studio: mark the identifier and term before filing for workshop staff.
        LBL-039|workshop log / Union Hall: mark the identifier and term before filing for event stewards.
        LBL-040|event folder / Design Lab: mark the identifier and term before filing for studio monitors.
        LBL-041|handover packet / Hillside Center: mark the identifier and term before filing for society teams.
        LBL-042|shift ledger / Union Hall: mark the identifier and term before filing for event stewards.
        LBL-043|desk copy / Design Lab: mark the identifier and term before filing for studio monitors.
        LBL-044|checkout envelope / Hillside Center: mark the identifier and term before filing for society teams.
        LBL-045|borrower slip / Union Hall: mark the identifier and term before filing for event stewards.
        LBL-046|workshop log / Field House: mark the identifier and term before filing for studio monitors.
        LBL-047|event folder / Hillside Center: mark the identifier and term before filing for society teams.
        LBL-048|handover packet / North Gym: mark the identifier and term before filing for event stewards.
        LBL-049|shift ledger / Field House: mark the identifier and term before filing for studio monitors.
        LBL-050|desk copy / Hillside Center: mark the identifier and term before filing for society teams.
        LBL-051|checkout envelope / North Gym: mark the identifier and term before filing for event stewards.
        LBL-052|borrower slip / Field House: mark the identifier and term before filing for studio monitors.
        LBL-053|workshop log / Orchard Annex: mark the identifier and term before filing for society teams.
        LBL-054|event folder / North Gym: mark the identifier and term before filing for event stewards.
        LBL-055|handover packet / Maple Library: mark the identifier and term before filing for studio monitors.
        LBL-056|shift ledger / Orchard Annex: mark the identifier and term before filing for society teams.
        LBL-057|desk copy / North Gym: mark the identifier and term before filing for event stewards.
        LBL-058|checkout envelope / Maple Library: mark the identifier and term before filing for studio monitors.
        LBL-059|borrower slip / Orchard Annex: mark the identifier and term before filing for society teams.
        LBL-060|workshop log / Science East: mark the identifier and term before filing for event stewards.
        LBL-061|event folder / Maple Library: mark the identifier and term before filing for studio monitors.
        LBL-062|handover packet / South Court: mark the identifier and term before filing for society teams.
        LBL-063|shift ledger / Science East: mark the identifier and term before filing for event stewards.
        LBL-064|desk copy / Maple Library: mark the identifier and term before filing for studio monitors.
        LBL-065|checkout envelope / South Court: mark the identifier and term before filing for society teams.
        LBL-066|borrower slip / Science East: mark the identifier and term before filing for event stewards.
        LBL-067|workshop log / Arts Loft: mark the identifier and term before filing for studio monitors.
        LBL-068|event folder / South Court: mark the identifier and term before filing for society teams.
        LBL-069|handover packet / Cedar Studio: mark the identifier and term before filing for event stewards.
        LBL-070|shift ledger / Arts Loft: mark the identifier and term before filing for studio monitors.
        LBL-071|desk copy / South Court: mark the identifier and term before filing for society teams.
        """;
    private static final Map<String, String> BY_CODE = load();

    private ReceiptLabels() {
    }

    public static Optional<String> readReceiptLabel(String code) {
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
