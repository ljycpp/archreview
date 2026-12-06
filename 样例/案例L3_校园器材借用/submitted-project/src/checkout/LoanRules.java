package checkout;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** Printed loan guidance by service desk and program. */
public final class LoanRules {
    private static final String DIRECTORY = """
        RULE-001|Cedar Studio / course groups: place the checkout slip in the desk copy; return to the issue counter.
        RULE-002|Union Hall / workshop staff: place the checkout slip in the event folder; return to the issue counter.
        RULE-003|Field House / event stewards: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-004|Orchard Annex / studio monitors: place the checkout slip in the handover packet; return to the issue counter.
        RULE-005|Science East / workshop staff: place the checkout slip in the event folder; return to the issue counter.
        RULE-006|Arts Loft / event stewards: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-007|Design Lab / studio monitors: place the checkout slip in the handover packet; return to the issue counter.
        RULE-008|Hillside Center / society teams: place the checkout slip in the event folder; return to the issue counter.
        RULE-009|North Gym / event stewards: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-010|Maple Library / studio monitors: place the checkout slip in the handover packet; return to the issue counter.
        RULE-011|South Court / society teams: place the checkout slip in the event folder; return to the issue counter.
        RULE-012|Cedar Studio / event stewards: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-013|Union Hall / studio monitors: place the checkout slip in the handover packet; return to the issue counter.
        RULE-014|Field House / society teams: place the checkout slip in the event folder; return to the issue counter.
        RULE-015|Orchard Annex / orientation groups: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-016|Science East / studio monitors: place the checkout slip in the handover packet; return to the issue counter.
        RULE-017|Arts Loft / society teams: place the checkout slip in the event folder; return to the issue counter.
        RULE-018|Design Lab / orientation groups: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-019|Hillside Center / coaching staff: place the checkout slip in the handover packet; return to the issue counter.
        RULE-020|North Gym / society teams: place the checkout slip in the event folder; return to the issue counter.
        RULE-021|Maple Library / orientation groups: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-022|South Court / coaching staff: place the checkout slip in the handover packet; return to the issue counter.
        RULE-023|Cedar Studio / society teams: place the checkout slip in the event folder; return to the issue counter.
        RULE-024|Union Hall / orientation groups: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-025|Field House / coaching staff: place the checkout slip in the handover packet; return to the issue counter.
        RULE-026|Orchard Annex / course groups: place the checkout slip in the event folder; return to the issue counter.
        RULE-027|Science East / orientation groups: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-028|Arts Loft / coaching staff: place the checkout slip in the handover packet; return to the issue counter.
        RULE-029|Design Lab / course groups: place the checkout slip in the event folder; return to the issue counter.
        RULE-030|Hillside Center / workshop staff: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-031|North Gym / coaching staff: place the checkout slip in the handover packet; return to the issue counter.
        RULE-032|Maple Library / course groups: place the checkout slip in the event folder; return to the issue counter.
        RULE-033|South Court / workshop staff: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-034|Cedar Studio / coaching staff: place the checkout slip in the handover packet; return to the issue counter.
        RULE-035|Union Hall / course groups: place the checkout slip in the event folder; return to the issue counter.
        RULE-036|Field House / workshop staff: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-037|Orchard Annex / event stewards: place the checkout slip in the handover packet; return to the issue counter.
        RULE-038|Science East / course groups: place the checkout slip in the event folder; return to the issue counter.
        RULE-039|Arts Loft / workshop staff: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-040|Design Lab / event stewards: place the checkout slip in the handover packet; return to the issue counter.
        RULE-041|Hillside Center / studio monitors: place the checkout slip in the borrower slip; return to the issue counter.
        RULE-042|North Gym / workshop staff: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-043|Maple Library / event stewards: place the checkout slip in the handover packet; return to the issue counter.
        RULE-044|South Court / studio monitors: place the checkout slip in the borrower slip; return to the issue counter.
        RULE-045|Cedar Studio / workshop staff: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-046|Union Hall / event stewards: place the checkout slip in the handover packet; return to the issue counter.
        RULE-047|Field House / studio monitors: place the checkout slip in the borrower slip; return to the issue counter.
        RULE-048|Orchard Annex / society teams: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-049|Science East / event stewards: place the checkout slip in the handover packet; return to the issue counter.
        RULE-050|Arts Loft / studio monitors: place the checkout slip in the borrower slip; return to the issue counter.
        RULE-051|Design Lab / society teams: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-052|Hillside Center / orientation groups: place the checkout slip in the handover packet; return to the issue counter.
        RULE-053|North Gym / studio monitors: place the checkout slip in the borrower slip; return to the issue counter.
        RULE-054|Maple Library / society teams: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-055|South Court / orientation groups: place the checkout slip in the handover packet; return to the issue counter.
        RULE-056|Cedar Studio / studio monitors: place the checkout slip in the borrower slip; return to the issue counter.
        RULE-057|Union Hall / society teams: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-058|Field House / orientation groups: place the checkout slip in the handover packet; return to the issue counter.
        RULE-059|Orchard Annex / coaching staff: place the checkout slip in the borrower slip; return to the issue counter.
        RULE-060|Science East / society teams: place the checkout slip in the checkout envelope; return to the issue counter.
        RULE-061|Arts Loft / orientation groups: place the checkout slip in the handover packet; return to the issue counter.
        """;
    private static final Map<String, String> BY_CODE = load();

    private LoanRules() {
    }

    public static Optional<String> readLoanGuide(String code) {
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
