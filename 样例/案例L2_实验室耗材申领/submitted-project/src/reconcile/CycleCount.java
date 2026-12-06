package reconcile;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Rooms and stages for routine stock counts. */
public final class CycleCount {
    private static final String DIRECTORY = """
        CYC-001|January: use the count table at North Bench and reconcile entries against the issued sheet.
        CYC-002|February: use the count table at Shared Stores and reconcile entries against the signed counterfoil.
        CYC-003|March: use the count table at West Workshop and reconcile entries against the supervisor register.
        CYC-004|April: use the count table at North Bench and reconcile entries against the issued sheet.
        CYC-005|May: use the count table at Shared Stores and reconcile entries against the signed counterfoil.
        CYC-006|June: use the count table at West Workshop and reconcile entries against the supervisor register.
        CYC-007|July: use the count table at North Bench and reconcile entries against the issued sheet.
        CYC-008|August: use the count table at Shared Stores and reconcile entries against the signed counterfoil.
        CYC-009|September: use the count table at West Workshop and reconcile entries against the supervisor register.
        CYC-010|October: use the count table at North Bench and reconcile entries against the issued sheet.
        CYC-011|November: use the count table at Shared Stores and reconcile entries against the signed counterfoil.
        CYC-012|December: use the count table at West Workshop and reconcile entries against the supervisor register.
        CYC-013|January: use the count table at Glass Annex and reconcile entries against the issued sheet.
        CYC-014|February: use the count table at Teaching Lab and reconcile entries against the signed counterfoil.
        CYC-015|March: use the count table at Weighing Room and reconcile entries against the supervisor register.
        CYC-016|April: use the count table at Glass Annex and reconcile entries against the issued sheet.
        CYC-017|May: use the count table at Teaching Lab and reconcile entries against the signed counterfoil.
        CYC-018|June: use the count table at Weighing Room and reconcile entries against the supervisor register.
        CYC-019|July: use the count table at Glass Annex and reconcile entries against the issued sheet.
        CYC-020|August: use the count table at Teaching Lab and reconcile entries against the signed counterfoil.
        CYC-021|September: use the count table at Weighing Room and reconcile entries against the supervisor register.
        CYC-022|October: use the count table at Glass Annex and reconcile entries against the issued sheet.
        CYC-023|November: use the count table at Teaching Lab and reconcile entries against the signed counterfoil.
        CYC-024|December: use the count table at Weighing Room and reconcile entries against the supervisor register.
        CYC-025|January: use the count table at Media Prep and reconcile entries against the issued sheet.
        CYC-026|February: use the count table at Sample Room and reconcile entries against the signed counterfoil.
        CYC-027|March: use the count table at Calibration Desk and reconcile entries against the supervisor register.
        CYC-028|April: use the count table at Media Prep and reconcile entries against the issued sheet.
        CYC-029|May: use the count table at Sample Room and reconcile entries against the signed counterfoil.
        CYC-030|June: use the count table at Calibration Desk and reconcile entries against the supervisor register.
        CYC-031|July: use the count table at Media Prep and reconcile entries against the issued sheet.
        CYC-032|August: use the count table at Sample Room and reconcile entries against the signed counterfoil.
        CYC-033|September: use the count table at Calibration Desk and reconcile entries against the supervisor register.
        CYC-034|October: use the count table at Media Prep and reconcile entries against the issued sheet.
        CYC-035|November: use the count table at Sample Room and reconcile entries against the signed counterfoil.
        CYC-036|December: use the count table at Calibration Desk and reconcile entries against the supervisor register.
        CYC-037|January: use the count table at Shared Stores and reconcile entries against the issued sheet.
        CYC-038|February: use the count table at West Workshop and reconcile entries against the signed counterfoil.
        CYC-039|March: use the count table at North Bench and reconcile entries against the handover folder.
        CYC-040|April: use the count table at Shared Stores and reconcile entries against the issued sheet.
        CYC-041|May: use the count table at West Workshop and reconcile entries against the signed counterfoil.
        CYC-042|June: use the count table at North Bench and reconcile entries against the handover folder.
        CYC-043|July: use the count table at Shared Stores and reconcile entries against the issued sheet.
        CYC-044|August: use the count table at West Workshop and reconcile entries against the signed counterfoil.
        CYC-045|September: use the count table at North Bench and reconcile entries against the handover folder.
        CYC-046|October: use the count table at Shared Stores and reconcile entries against the issued sheet.
        CYC-047|November: use the count table at West Workshop and reconcile entries against the signed counterfoil.
        CYC-048|December: use the count table at North Bench and reconcile entries against the handover folder.
        CYC-049|January: use the count table at Teaching Lab and reconcile entries against the issued sheet.
        CYC-050|February: use the count table at Weighing Room and reconcile entries against the signed counterfoil.
        CYC-051|March: use the count table at Glass Annex and reconcile entries against the handover folder.
        CYC-052|April: use the count table at Teaching Lab and reconcile entries against the issued sheet.
        CYC-053|May: use the count table at Weighing Room and reconcile entries against the signed counterfoil.
        CYC-054|June: use the count table at Glass Annex and reconcile entries against the handover folder.
        CYC-055|July: use the count table at Teaching Lab and reconcile entries against the issued sheet.
        CYC-056|August: use the count table at Weighing Room and reconcile entries against the signed counterfoil.
        CYC-057|September: use the count table at Glass Annex and reconcile entries against the handover folder.
        CYC-058|October: use the count table at Teaching Lab and reconcile entries against the issued sheet.
        CYC-059|November: use the count table at Weighing Room and reconcile entries against the signed counterfoil.
        CYC-060|December: use the count table at Glass Annex and reconcile entries against the handover folder.
        CYC-061|January: use the count table at Sample Room and reconcile entries against the issued sheet.
        CYC-062|February: use the count table at Calibration Desk and reconcile entries against the signed counterfoil.
        CYC-063|March: use the count table at Media Prep and reconcile entries against the handover folder.
        CYC-064|April: use the count table at Sample Room and reconcile entries against the issued sheet.
        CYC-065|May: use the count table at Calibration Desk and reconcile entries against the signed counterfoil.
        CYC-066|June: use the count table at Media Prep and reconcile entries against the handover folder.
        CYC-067|July: use the count table at Sample Room and reconcile entries against the issued sheet.
        CYC-068|August: use the count table at Calibration Desk and reconcile entries against the signed counterfoil.
        """;
    private static final Map<String, String> BY_CODE = load();

    private CycleCount() {
    }

    public static Optional<String> lookupCountSchedule(String code) {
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
