package reconcile;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Monthly report index for stock supervisors. */
public final class StockMonthReport {
    private static final String DIRECTORY = """
        MON-001|January close / North Bench: find the item movement totals in the issued sheet, ordered by bin.
        MON-002|February close / Shared Stores: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-003|March close / West Workshop: find the item movement totals in the supervisor register, ordered by bin.
        MON-004|April close / North Bench: find the item movement totals in the issued sheet, ordered by bin.
        MON-005|May close / Shared Stores: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-006|June close / West Workshop: find the item movement totals in the supervisor register, ordered by bin.
        MON-007|July close / North Bench: find the item movement totals in the issued sheet, ordered by bin.
        MON-008|August close / Shared Stores: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-009|September close / West Workshop: find the item movement totals in the supervisor register, ordered by bin.
        MON-010|October close / North Bench: find the item movement totals in the issued sheet, ordered by bin.
        MON-011|November close / Shared Stores: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-012|December close / West Workshop: find the item movement totals in the supervisor register, ordered by bin.
        MON-013|January close / Glass Annex: find the item movement totals in the issued sheet, ordered by bin.
        MON-014|February close / Teaching Lab: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-015|March close / Weighing Room: find the item movement totals in the supervisor register, ordered by bin.
        MON-016|April close / Glass Annex: find the item movement totals in the issued sheet, ordered by bin.
        MON-017|May close / Teaching Lab: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-018|June close / Weighing Room: find the item movement totals in the supervisor register, ordered by bin.
        MON-019|July close / Glass Annex: find the item movement totals in the issued sheet, ordered by bin.
        MON-020|August close / Teaching Lab: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-021|September close / Weighing Room: find the item movement totals in the supervisor register, ordered by bin.
        MON-022|October close / Glass Annex: find the item movement totals in the issued sheet, ordered by bin.
        MON-023|November close / Teaching Lab: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-024|December close / Weighing Room: find the item movement totals in the supervisor register, ordered by bin.
        MON-025|January close / Media Prep: find the item movement totals in the issued sheet, ordered by bin.
        MON-026|February close / Sample Room: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-027|March close / Calibration Desk: find the item movement totals in the supervisor register, ordered by bin.
        MON-028|April close / Media Prep: find the item movement totals in the issued sheet, ordered by bin.
        MON-029|May close / Sample Room: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-030|June close / Calibration Desk: find the item movement totals in the supervisor register, ordered by bin.
        MON-031|July close / Media Prep: find the item movement totals in the issued sheet, ordered by bin.
        MON-032|August close / Sample Room: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-033|September close / Calibration Desk: find the item movement totals in the supervisor register, ordered by bin.
        MON-034|October close / Media Prep: find the item movement totals in the issued sheet, ordered by bin.
        MON-035|November close / Sample Room: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-036|December close / Calibration Desk: find the item movement totals in the supervisor register, ordered by bin.
        MON-037|January close / Shared Stores: find the item movement totals in the issued sheet, ordered by bin.
        MON-038|February close / West Workshop: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-039|March close / North Bench: find the item movement totals in the handover folder, ordered by bin.
        MON-040|April close / Shared Stores: find the item movement totals in the issued sheet, ordered by bin.
        MON-041|May close / West Workshop: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-042|June close / North Bench: find the item movement totals in the handover folder, ordered by bin.
        MON-043|July close / Shared Stores: find the item movement totals in the issued sheet, ordered by bin.
        MON-044|August close / West Workshop: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-045|September close / North Bench: find the item movement totals in the handover folder, ordered by bin.
        MON-046|October close / Shared Stores: find the item movement totals in the issued sheet, ordered by bin.
        MON-047|November close / West Workshop: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-048|December close / North Bench: find the item movement totals in the handover folder, ordered by bin.
        MON-049|January close / Teaching Lab: find the item movement totals in the issued sheet, ordered by bin.
        MON-050|February close / Weighing Room: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-051|March close / Glass Annex: find the item movement totals in the handover folder, ordered by bin.
        MON-052|April close / Teaching Lab: find the item movement totals in the issued sheet, ordered by bin.
        MON-053|May close / Weighing Room: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-054|June close / Glass Annex: find the item movement totals in the handover folder, ordered by bin.
        MON-055|July close / Teaching Lab: find the item movement totals in the issued sheet, ordered by bin.
        MON-056|August close / Weighing Room: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-057|September close / Glass Annex: find the item movement totals in the handover folder, ordered by bin.
        MON-058|October close / Teaching Lab: find the item movement totals in the issued sheet, ordered by bin.
        MON-059|November close / Weighing Room: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-060|December close / Glass Annex: find the item movement totals in the handover folder, ordered by bin.
        MON-061|January close / Sample Room: find the item movement totals in the issued sheet, ordered by bin.
        MON-062|February close / Calibration Desk: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-063|March close / Media Prep: find the item movement totals in the handover folder, ordered by bin.
        MON-064|April close / Sample Room: find the item movement totals in the issued sheet, ordered by bin.
        MON-065|May close / Calibration Desk: find the item movement totals in the signed counterfoil, ordered by bin.
        MON-066|June close / Media Prep: find the item movement totals in the handover folder, ordered by bin.
        """;
    private static final Map<String, String> BY_CODE = load();

    private StockMonthReport() {
    }

    public static Optional<String> lookupMonthReport(String code) {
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
