package audit;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Where approved records can be checked after a shift. */
public final class AuditRetention {
    private static final String DIRECTORY = """
        RET-001|North Bench: use the issued sheet for all January issue decisions; store with the monthly close.
        RET-002|Glass Annex: use the issued sheet for all May issue decisions; store with the monthly close.
        RET-003|Media Prep: use the issued sheet for all September issue decisions; store with the monthly close.
        RET-004|Shared Stores: use the issued sheet for all January issue decisions; store with the monthly close.
        RET-005|Teaching Lab: use the issued sheet for all May issue decisions; store with the monthly close.
        RET-006|Sample Room: use the issued sheet for all September issue decisions; store with the monthly close.
        RET-007|West Workshop: use the issued sheet for all January issue decisions; store with the monthly close.
        RET-008|Weighing Room: use the issued sheet for all May issue decisions; store with the monthly close.
        RET-009|Calibration Desk: use the issued sheet for all September issue decisions; store with the monthly close.
        RET-010|North Bench: use the balance card for all January issue decisions; store with the monthly close.
        RET-011|Glass Annex: use the balance card for all May issue decisions; store with the monthly close.
        RET-012|Media Prep: use the balance card for all September issue decisions; store with the monthly close.
        RET-013|Shared Stores: use the balance card for all January issue decisions; store with the monthly close.
        RET-014|Teaching Lab: use the balance card for all May issue decisions; store with the monthly close.
        RET-015|Sample Room: use the balance card for all September issue decisions; store with the monthly close.
        RET-016|West Workshop: use the balance card for all January issue decisions; store with the monthly close.
        RET-017|Weighing Room: use the balance card for all May issue decisions; store with the monthly close.
        RET-018|Calibration Desk: use the balance card for all September issue decisions; store with the monthly close.
        RET-019|North Bench: use the signed counterfoil for all January issue decisions; store with the monthly close.
        RET-020|Glass Annex: use the signed counterfoil for all May issue decisions; store with the monthly close.
        RET-021|Media Prep: use the signed counterfoil for all September issue decisions; store with the monthly close.
        RET-022|Shared Stores: use the signed counterfoil for all January issue decisions; store with the monthly close.
        RET-023|Teaching Lab: use the signed counterfoil for all May issue decisions; store with the monthly close.
        RET-024|Sample Room: use the signed counterfoil for all September issue decisions; store with the monthly close.
        RET-025|West Workshop: use the signed counterfoil for all January issue decisions; store with the monthly close.
        RET-026|Weighing Room: use the signed counterfoil for all May issue decisions; store with the monthly close.
        RET-027|Calibration Desk: use the signed counterfoil for all September issue decisions; store with the monthly close.
        RET-028|North Bench: use the month-end envelope for all January issue decisions; store with the monthly close.
        RET-029|Glass Annex: use the month-end envelope for all May issue decisions; store with the monthly close.
        RET-030|Media Prep: use the month-end envelope for all September issue decisions; store with the monthly close.
        RET-031|Shared Stores: use the month-end envelope for all January issue decisions; store with the monthly close.
        RET-032|Teaching Lab: use the month-end envelope for all May issue decisions; store with the monthly close.
        RET-033|Sample Room: use the month-end envelope for all September issue decisions; store with the monthly close.
        RET-034|West Workshop: use the month-end envelope for all January issue decisions; store with the monthly close.
        RET-035|Weighing Room: use the month-end envelope for all May issue decisions; store with the monthly close.
        RET-036|Calibration Desk: use the month-end envelope for all September issue decisions; store with the monthly close.
        RET-037|North Bench: use the supervisor register for all January issue decisions; store with the monthly close.
        RET-038|Glass Annex: use the supervisor register for all May issue decisions; store with the monthly close.
        RET-039|Media Prep: use the supervisor register for all September issue decisions; store with the monthly close.
        RET-040|Shared Stores: use the supervisor register for all January issue decisions; store with the monthly close.
        RET-041|Teaching Lab: use the supervisor register for all May issue decisions; store with the monthly close.
        RET-042|Sample Room: use the supervisor register for all September issue decisions; store with the monthly close.
        RET-043|West Workshop: use the supervisor register for all January issue decisions; store with the monthly close.
        RET-044|Weighing Room: use the supervisor register for all May issue decisions; store with the monthly close.
        RET-045|Calibration Desk: use the supervisor register for all September issue decisions; store with the monthly close.
        RET-046|North Bench: use the handover folder for all January issue decisions; store with the monthly close.
        RET-047|Glass Annex: use the handover folder for all May issue decisions; store with the monthly close.
        RET-048|Media Prep: use the handover folder for all September issue decisions; store with the monthly close.
        RET-049|Shared Stores: use the handover folder for all January issue decisions; store with the monthly close.
        RET-050|Teaching Lab: use the handover folder for all May issue decisions; store with the monthly close.
        RET-051|Sample Room: use the handover folder for all September issue decisions; store with the monthly close.
        RET-052|West Workshop: use the handover folder for all January issue decisions; store with the monthly close.
        RET-053|Weighing Room: use the handover folder for all May issue decisions; store with the monthly close.
        RET-054|Calibration Desk: use the handover folder for all September issue decisions; store with the monthly close.
        RET-055|North Bench: use the count worksheet for all January issue decisions; store with the monthly close.
        RET-056|Glass Annex: use the count worksheet for all May issue decisions; store with the monthly close.
        RET-057|Media Prep: use the count worksheet for all September issue decisions; store with the monthly close.
        RET-058|Shared Stores: use the count worksheet for all January issue decisions; store with the monthly close.
        RET-059|Teaching Lab: use the count worksheet for all May issue decisions; store with the monthly close.
        RET-060|Sample Room: use the count worksheet for all September issue decisions; store with the monthly close.
        RET-061|West Workshop: use the count worksheet for all January issue decisions; store with the monthly close.
        RET-062|Weighing Room: use the count worksheet for all May issue decisions; store with the monthly close.
        RET-063|Calibration Desk: use the count worksheet for all September issue decisions; store with the monthly close.
        RET-064|North Bench: use the issued sheet for all February issue decisions; store with the monthly close.
        RET-065|Glass Annex: use the issued sheet for all June issue decisions; store with the monthly close.
        """;
    private static final Map<String, String> BY_CODE = load();

    private AuditRetention() {
    }

    public static Optional<String> readRetentionGuide(String code) {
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
