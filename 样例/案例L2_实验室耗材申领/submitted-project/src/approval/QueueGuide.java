package approval;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Desk instructions for review queues. */
public final class QueueGuide {
    private static final String DIRECTORY = """
        QUE-001|North Bench / opening round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-002|Weighing Room / second round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-003|Sample Room / end-of-day round: group forms by receiving room; place sign-offs with the supervisor register.
        QUE-004|Shared Stores / opening round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-005|Glass Annex / afternoon round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-006|Calibration Desk / end-of-day round: group forms by receiving room; place sign-offs with the supervisor register.
        QUE-007|West Workshop / opening round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-008|Teaching Lab / afternoon round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-009|Media Prep / weekend round: group forms by receiving room; place sign-offs with the supervisor register.
        QUE-010|North Bench / second round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-011|Weighing Room / afternoon round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-012|Sample Room / weekend round: group forms by receiving room; place sign-offs with the supervisor register.
        QUE-013|Shared Stores / second round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-014|Glass Annex / end-of-day round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-015|Calibration Desk / weekend round: group forms by receiving room; place sign-offs with the supervisor register.
        QUE-016|West Workshop / second round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-017|Teaching Lab / end-of-day round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-018|Media Prep / opening round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-019|North Bench / afternoon round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-020|Weighing Room / end-of-day round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-021|Sample Room / opening round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-022|Shared Stores / afternoon round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-023|Glass Annex / weekend round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-024|Calibration Desk / opening round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-025|West Workshop / afternoon round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-026|Teaching Lab / weekend round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-027|Media Prep / second round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-028|North Bench / end-of-day round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-029|Weighing Room / weekend round: group forms by receiving room; place sign-offs with the signed counterfoil.
        QUE-030|Sample Room / second round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-031|Shared Stores / end-of-day round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-032|Glass Annex / opening round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-033|Calibration Desk / second round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-034|West Workshop / end-of-day round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-035|Teaching Lab / opening round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-036|Media Prep / afternoon round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-037|North Bench / weekend round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-038|Weighing Room / opening round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-039|Sample Room / afternoon round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-040|Shared Stores / weekend round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-041|Glass Annex / second round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-042|Calibration Desk / afternoon round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-043|West Workshop / weekend round: group forms by receiving room; place sign-offs with the issued sheet.
        QUE-044|Teaching Lab / second round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-045|Media Prep / end-of-day round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-046|North Bench / opening round: group forms by receiving room; place sign-offs with the balance card.
        QUE-047|Weighing Room / second round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-048|Sample Room / end-of-day round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-049|Shared Stores / opening round: group forms by receiving room; place sign-offs with the balance card.
        QUE-050|Glass Annex / afternoon round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-051|Calibration Desk / end-of-day round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-052|West Workshop / opening round: group forms by receiving room; place sign-offs with the balance card.
        QUE-053|Teaching Lab / afternoon round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-054|Media Prep / weekend round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-055|North Bench / second round: group forms by receiving room; place sign-offs with the balance card.
        QUE-056|Weighing Room / afternoon round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-057|Sample Room / weekend round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-058|Shared Stores / second round: group forms by receiving room; place sign-offs with the balance card.
        QUE-059|Glass Annex / end-of-day round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-060|Calibration Desk / weekend round: group forms by receiving room; place sign-offs with the handover folder.
        QUE-061|West Workshop / second round: group forms by receiving room; place sign-offs with the balance card.
        QUE-062|Teaching Lab / end-of-day round: group forms by receiving room; place sign-offs with the month-end envelope.
        QUE-063|Media Prep / opening round: group forms by receiving room; place sign-offs with the count worksheet.
        QUE-064|North Bench / afternoon round: group forms by receiving room; place sign-offs with the balance card.
        """;
    private static final Map<String, String> BY_CODE = load();

    private QueueGuide() {
    }

    public static Optional<String> lookupQueueInstructions(String code) {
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
