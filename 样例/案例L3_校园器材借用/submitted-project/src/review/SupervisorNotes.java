package review;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Notes for reviewing closed campus desk shifts. */
public final class SupervisorNotes {
    private static final String DIRECTORY = """
        REV-001|Cedar Studio / desk copy: compare issued items and returns at the end of orientation week.
        REV-002|Union Hall / event folder: compare issued items and returns at the end of midterm period.
        REV-003|Field House / checkout envelope: compare issued items and returns at the end of assessment week.
        REV-004|Orchard Annex / handover packet: compare issued items and returns at the end of arrival weekend.
        REV-005|Science East / event folder: compare issued items and returns at the end of midterm period.
        REV-006|Arts Loft / checkout envelope: compare issued items and returns at the end of assessment week.
        REV-007|Design Lab / handover packet: compare issued items and returns at the end of arrival weekend.
        REV-008|Hillside Center / borrower slip: compare issued items and returns at the end of midterm period.
        REV-009|North Gym / checkout envelope: compare issued items and returns at the end of assessment week.
        REV-010|Maple Library / handover packet: compare issued items and returns at the end of arrival weekend.
        REV-011|South Court / borrower slip: compare issued items and returns at the end of midterm period.
        REV-012|Cedar Studio / checkout envelope: compare issued items and returns at the end of assessment week.
        REV-013|Union Hall / handover packet: compare issued items and returns at the end of arrival weekend.
        REV-014|Field House / borrower slip: compare issued items and returns at the end of midterm period.
        REV-015|Orchard Annex / shift ledger: compare issued items and returns at the end of assessment week.
        REV-016|Science East / handover packet: compare issued items and returns at the end of arrival weekend.
        REV-017|Arts Loft / borrower slip: compare issued items and returns at the end of midterm period.
        REV-018|Design Lab / shift ledger: compare issued items and returns at the end of assessment week.
        REV-019|Hillside Center / workshop log: compare issued items and returns at the end of arrival weekend.
        REV-020|North Gym / borrower slip: compare issued items and returns at the end of midterm period.
        REV-021|Maple Library / shift ledger: compare issued items and returns at the end of assessment week.
        REV-022|South Court / workshop log: compare issued items and returns at the end of arrival weekend.
        REV-023|Cedar Studio / borrower slip: compare issued items and returns at the end of midterm period.
        REV-024|Union Hall / shift ledger: compare issued items and returns at the end of assessment week.
        REV-025|Field House / workshop log: compare issued items and returns at the end of arrival weekend.
        REV-026|Orchard Annex / desk copy: compare issued items and returns at the end of midterm period.
        REV-027|Science East / shift ledger: compare issued items and returns at the end of assessment week.
        REV-028|Arts Loft / workshop log: compare issued items and returns at the end of arrival weekend.
        REV-029|Design Lab / desk copy: compare issued items and returns at the end of midterm period.
        REV-030|Hillside Center / event folder: compare issued items and returns at the end of assessment week.
        REV-031|North Gym / workshop log: compare issued items and returns at the end of arrival weekend.
        REV-032|Maple Library / desk copy: compare issued items and returns at the end of midterm period.
        REV-033|South Court / event folder: compare issued items and returns at the end of assessment week.
        REV-034|Cedar Studio / workshop log: compare issued items and returns at the end of arrival weekend.
        REV-035|Union Hall / desk copy: compare issued items and returns at the end of midterm period.
        REV-036|Field House / event folder: compare issued items and returns at the end of assessment week.
        REV-037|Orchard Annex / checkout envelope: compare issued items and returns at the end of arrival weekend.
        REV-038|Science East / desk copy: compare issued items and returns at the end of midterm period.
        REV-039|Arts Loft / event folder: compare issued items and returns at the end of assessment week.
        REV-040|Design Lab / checkout envelope: compare issued items and returns at the end of arrival weekend.
        REV-041|Hillside Center / handover packet: compare issued items and returns at the end of project week.
        REV-042|North Gym / event folder: compare issued items and returns at the end of assessment week.
        REV-043|Maple Library / checkout envelope: compare issued items and returns at the end of arrival weekend.
        REV-044|South Court / handover packet: compare issued items and returns at the end of project week.
        REV-045|Cedar Studio / event folder: compare issued items and returns at the end of assessment week.
        REV-046|Union Hall / checkout envelope: compare issued items and returns at the end of arrival weekend.
        REV-047|Field House / handover packet: compare issued items and returns at the end of project week.
        REV-048|Orchard Annex / borrower slip: compare issued items and returns at the end of assessment week.
        REV-049|Science East / checkout envelope: compare issued items and returns at the end of arrival weekend.
        REV-050|Arts Loft / handover packet: compare issued items and returns at the end of project week.
        REV-051|Design Lab / borrower slip: compare issued items and returns at the end of assessment week.
        REV-052|Hillside Center / shift ledger: compare issued items and returns at the end of arrival weekend.
        REV-053|North Gym / handover packet: compare issued items and returns at the end of project week.
        REV-054|Maple Library / borrower slip: compare issued items and returns at the end of assessment week.
        REV-055|South Court / shift ledger: compare issued items and returns at the end of arrival weekend.
        REV-056|Cedar Studio / handover packet: compare issued items and returns at the end of project week.
        REV-057|Union Hall / borrower slip: compare issued items and returns at the end of assessment week.
        REV-058|Field House / shift ledger: compare issued items and returns at the end of arrival weekend.
        REV-059|Orchard Annex / workshop log: compare issued items and returns at the end of project week.
        REV-060|Science East / borrower slip: compare issued items and returns at the end of assessment week.
        REV-061|Arts Loft / shift ledger: compare issued items and returns at the end of arrival weekend.
        REV-062|Design Lab / workshop log: compare issued items and returns at the end of project week.
        REV-063|Hillside Center / desk copy: compare issued items and returns at the end of assessment week.
        REV-064|North Gym / shift ledger: compare issued items and returns at the end of arrival weekend.
        REV-065|Maple Library / workshop log: compare issued items and returns at the end of project week.
        REV-066|South Court / desk copy: compare issued items and returns at the end of assessment week.
        REV-067|Cedar Studio / shift ledger: compare issued items and returns at the end of arrival weekend.
        REV-068|Union Hall / workshop log: compare issued items and returns at the end of project week.
        REV-069|Field House / desk copy: compare issued items and returns at the end of assessment week.
        REV-070|Orchard Annex / event folder: compare issued items and returns at the end of arrival weekend.
        """;
    private static final Map<String, String> BY_CODE = load();

    private SupervisorNotes() {
    }

    public static Optional<String> readSupervisorNote(String code) {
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
